"""The task: relocalise every non-keyframe frame against a local map built from ground-truth depth and poses.

Protocol (the C23 protocol, unchanged):
  keyframes      every 10th frame; a query uses the keyframes within +-20 frames (usually 4)
  map            'same': each keyframe contributes the SAME picker's K points (with depth), lifted to 3D with its true pose;
                 keyframes = those within +-20 frames of the query (temporal window = perfect retrieval, includes future frames)
                 'ret<k>': same keyframe points, but the database is ALL keyframes of the flight and a query is matched against
                 the top-k by image retrieval (VLAD over the SuperPoint descriptors of each frame's 300 strongest candidates,
                 64-word codebook learnt on the flight's keyframes). No time information is used: the localisation setting.
                 'dense': each keyframe contributes its strongest 300 points with depth
  matching       'nn': mutual nearest neighbour on SuperPoint descriptors (query picks vs all map points)
                 'lg': LightGlue (SuperPoint weights) between the query picks and each keyframe's map points in turn;
                       a query point keeps its highest-scoring match over the keyframes
  solver         cv2.solvePnPRansac, 3 px, 2000 iterations, confidence 0.9999, >= 6 inliers
                 'ippe' (R19, off by default): also a planar hypothesis (homography RANSAC + IPPE), the pose with more inliers is refined
  errors         rotation (deg) and camera position (cm) against the true pose; fail thresholds are applied later (export/page)
  repeatability  share of kept points (with depth) re-found at +1/+5/+10 frames: lifted with true depth and pose, projected into
                 the later frame, within 3 px of one of its strongest 300 candidates whose depth agrees within 5 %
Output rows per query: flight, q, err_cm, rot_deg, n_sel, n_match, n_inl, rep1, rep5, rep10 (see docs/data_spec.md).
"""
import os, time
import re
import numpy as np, cv2
from multiprocessing import Pool
from scipy.spatial import cKDTree
from .data import Flight, to3d, DEPTH_MAX, KMAT, FX, FY, CX, CY, W, H
from .cache import Cands
from .pickers import parse as parse_picker

REP_LAGS = (1, 5, 10)
COLS = ['flight', 'q', 'err_cm', 'rot_deg', 'n_sel', 'n_match', 'n_inl', 'rep1', 'rep5', 'rep10']
PNP_SEED = int(os.environ.get('KPBENCH_PNP_SEED', 0))   # PnP RANSAC seed (kpbench.run --seed; 0 = every stored run): k > 0 shuffles the correspondences, see pnp


def match_mutual(dA, dB):
    sim = dA.astype(np.float32) @ dB.astype(np.float32).T
    m1 = sim.argmax(1); m0 = sim.argmax(0)
    mu = np.flatnonzero(m0[m1] == np.arange(len(m1)))
    return mu, m1[mu]


_LG = None


def lightglue():
    """LightGlue with SuperPoint weights, loaded once per process (DEV env: cuda | cpu, default cuda if available)"""
    global _LG
    if _LG is None:
        import torch
        from lightglue import LightGlue
        dev = os.environ.get('DEV') or ('cuda' if torch.cuda.is_available() else 'cpu')
        _LG = (LightGlue(features='superpoint').eval().to(dev), dev)
    return _LG


def match_lightglue(uvq, dq, kfs):
    """query points (uv, desc) against each keyframe's (uv, desc) with LightGlue; kfs = [(uv_k, desc_k), ...]
    -> (query indices, (keyframe index, point index) per match): the best-scoring match of every query point"""
    import torch
    LG, dev = lightglue()
    best = {}
    with torch.no_grad():
        fq = dict(keypoints=torch.from_numpy(uvq.astype(np.float32))[None].to(dev),
                  descriptors=torch.from_numpy(dq.astype(np.float32))[None].to(dev),
                  image_size=torch.tensor([[W, H]], dtype=torch.float32, device=dev))
        for ki, (uvk, dk) in enumerate(kfs):
            if len(uvk) < 2:
                continue
            fk = dict(keypoints=torch.from_numpy(uvk.astype(np.float32))[None].to(dev),
                      descriptors=torch.from_numpy(dk.astype(np.float32))[None].to(dev),
                      image_size=torch.tensor([[W, H]], dtype=torch.float32, device=dev))
            out = LG({'image0': fq, 'image1': fk})
            m = out['matches'][0].cpu().numpy(); sc = out['scores'][0].cpu().numpy()
            for (a, b), s in zip(m, sc):
                if a not in best or s > best[a][0]:
                    best[a] = (float(s), ki, int(b))
    qi = np.array(sorted(best), int)
    return qi, [(best[a][1], best[a][2]) for a in qi]


def planar_hypothesis(obj, img):
    """R19: pose from the dominant plane of the matches -> (rvec, tvec, inlier indices) or None. Plane = SVD of the map points,
    homography RANSAC (3 px) on the in-plane coordinates, plane refit on its inliers, IPPE (two poses); the pose with more inliers
    over ALL matches at 3 px with the true 3D points wins. Uses matches only: no true pose, no labels."""
    def axes(P):
        c = np.median(P, 0); V = np.linalg.svd(P - c, full_matrices=False)[2]
        return c, V * np.array([[1.], [1.], [np.sign(np.linalg.det(V)) or 1.]])     # rows = plane x, y, normal; a rotation
    c, V = axes(obj.reshape(-1, 3)); o = obj.reshape(-1, 3); uv = img.reshape(-1, 2)
    _, mask = cv2.findHomography((o - c) @ V[:2].T, uv, cv2.RANSAC, 3.0, maxIters=2000, confidence=0.9999)
    if mask is None or mask.sum() < 6:
        return None
    h = mask.ravel() > 0; c, V = axes(o[h]); pl = (o[h] - c) @ V.T; pl[:, 2] = 0
    n, rs, ts, _ = cv2.solvePnPGeneric(pl.reshape(-1, 1, 3), uv[h].reshape(-1, 1, 2), KMAT, None, flags=cv2.SOLVEPNP_IPPE)
    best = None
    for rp, tp in zip(rs, ts):
        Rp = cv2.Rodrigues(rp)[0]; R = Rp @ V; t = tp.ravel() - R @ c
        pr = cv2.projectPoints(o.reshape(-1, 1, 3), cv2.Rodrigues(R)[0], t, KMAT, None)[0].reshape(-1, 2)
        inl = np.flatnonzero((np.linalg.norm(pr - uv, axis=1) < 3.0) & ((o @ R[2] + t[2]) > 0))
        if best is None or len(inl) > len(best[2]):
            best = (cv2.Rodrigues(R)[0], t.reshape(3, 1), inl)
    return best if best is not None and len(best[2]) >= 6 else None


def pnp(obj, img, Rq, tq, full=False, solver='ap3p'):
    """-> (err_cm, rot_deg, n_inl); err/rot None when no pose. full=True appends (R, tvec, inlier indices) or None.
    RANSAC with the AP3P minimal solver (3 px, 2000 it, conf 0.9999), then Levenberg-Marquardt refinement on all inliers,
    as in hloc / visuallocalization.net. The OpenCV RNG is seeded per query, so a run is reproducible exactly.
    Errors as in the visual localisation benchmarks: position = distance between the estimated and true camera CENTRES
    in metres (c = -R^T t), rotation = angle of R_est R_true^T in degrees.
    solver='ippe' adds planar_hypothesis and keeps it when it has more inliers than AP3P (ties: AP3P), same LM refinement."""
    none = (None, None, 0) + ((None,) if full else ())
    if len(obj) < 6:
        return none
    obj = np.ascontiguousarray(obj.reshape(-1, 1, 3), dtype=np.float64); img = np.ascontiguousarray(img.reshape(-1, 1, 2), dtype=np.float64)
    perm = None
    if PNP_SEED:                                      # solvePnPRansac samples from a fixed internal RNG that cv2.setRNGSeed does not reach
        perm = np.random.default_rng(PNP_SEED).permutation(len(obj)); obj, img = obj[perm], img[perm]   # (checked 23 Dec): a seed = an order
    try:
        cv2.setRNGSeed(PNP_SEED)
        ok, rvec, tvec, inl = cv2.solvePnPRansac(obj, img, KMAT, None, reprojectionError=3.0, iterationsCount=2000,
                                                 confidence=0.9999, flags=cv2.SOLVEPNP_AP3P)
        if solver == 'ippe':
            alt = planar_hypothesis(obj, img)
            if alt is not None and (not ok or inl is None or len(alt[2]) > len(inl)):
                ok, rvec, tvec, inl = True, alt[0], alt[1], alt[2]
        if not ok or inl is None or len(inl) < 6:
            return none
        inl = inl.ravel()
        rvec, tvec = cv2.solvePnPRefineLM(obj[inl], img[inl], KMAT, None, rvec, tvec)
    except cv2.error:
        return none
    if perm is not None:
        inl = perm[inl]                               # inlier indices back in the caller's order
    R, _ = cv2.Rodrigues(rvec); R_gt = Rq.T
    rot = float(np.degrees(np.arccos(np.clip((np.trace(R.T @ R_gt) - 1) / 2, -1, 1))))
    c_est = -R.T @ tvec.ravel()                       # estimated camera centre in the world frame
    err = float(np.linalg.norm(c_est - tq) * 100)     # tq = true camera centre
    out = (round(err, 3), round(rot, 4), int(len(inl)))
    return out + ((R, tvec.ravel(), inl),) if full else out


def vlad_codebook(C, frames, k=64, seed=0, cap=60000):
    """k-means codebook over the descriptors of the 300 strongest candidates of the given frames"""
    from scipy.cluster.vq import kmeans2
    D = np.concatenate([C.frame(f)[4][:300] for f in frames]).astype(np.float32)
    if len(D) > cap:
        D = D[np.random.default_rng(seed).choice(len(D), cap, replace=False)]
    cb, _ = kmeans2(D, k, minit='++', seed=seed)
    return cb


def vlad(desc, cb):
    """VLAD global descriptor of one frame: residuals to the nearest word, intra-normalised, signed sqrt, L2"""
    d = desc[:300].astype(np.float32)
    a = np.argmax(d @ cb.T - 0.5 * (cb ** 2).sum(1)[None], 1)
    V = np.zeros_like(cb); np.add.at(V, a, d - cb[a])
    V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
    v = V.ravel(); v = np.sign(v) * np.sqrt(np.abs(v))
    return v / (np.linalg.norm(v) + 1e-9)


def retrieval(C, F, mapmode):
    """mapmode 'ret<k>' -> function q -> top-k keyframes by VLAD similarity; 'past<k>' -> the k newest past keyframes; otherwise F.near (temporal window)"""
    p = re.fullmatch(r'past([0-9]+)', mapmode)
    if p:                                           # past<k>: the k newest keyframes before the query (kpbench.mapmodes)
        from .mapmodes import past_near
        return past_near(F, int(p.group(1)))
    m = re.fullmatch(r'ret([0-9]+)', mapmode)
    if not m:
        return F.near
    k = int(m.group(1)); cb = vlad_codebook(C, F.keyframes)
    KV = np.stack([vlad(C.frame(f)[4], cb) for f in F.keyframes])
    def near(q):
        sim = KV @ vlad(C.frame(q)[4], cb)
        return [F.keyframes[i] for i in np.argsort(-sim)[:k]]
    return near


def _worker(job):
    """job = (q, obj, img, Rq, tq, solver) -> (q, pnp row); a 7th entry mq (pick index of each match, T59) also returns the
    PnP inliers as pick indices: (q, (row, sorted inlier pick indices or None when no pose))"""
    q, obj, img, Rq, tq, solver = job[:6]
    if len(job) == 6:
        return q, pnp(obj, img, Rq, tq, solver=solver)
    *row, sol = pnp(obj, img, Rq, tq, full=True, solver=solver)
    return q, (tuple(row), None if sol is None else sorted(int(x) for x in np.asarray(job[6])[sol[2]]))


def onplane(u, v, z, idx, tol=0.3, n_fit=300):
    """R20: plane labels of the picked candidates idx. Dominant plane of the frame = RANSAC over the strongest n_fit candidates
    with depth (the labels.plane_frac fit: 300 trials, 30 cm, seed 0); a pick is on-plane when it has depth and lies within tol.
    -> [share of picks with depth that are on-plane, picks with depth, plane share of the fit set], per-pick labels (1/0, None = no depth)"""
    from .pickers import dominant_plane
    ok = np.flatnonzero(z < DEPTH_MAX)[:n_fit]
    idx = np.asarray(idx, int); has = z[idx] < DEPTH_MAX
    a, n, cnt = dominant_plane(to3d(u[ok], v[ok], z[ok]), tol) if len(ok) else (None, None, 0)
    if a is None or not has.any():
        return [None, int(has.sum()), None], [None] * len(idx)
    on = np.abs((to3d(u[idx], v[idx], z[idx]) - a) @ n) < tol
    return [round(float(on[has].mean()), 4), int(has.sum()), round(cnt / len(ok), 4)], [int(x) if h else None for x, h in zip(on, has)]


def repeat(F, C, q, idx, trees):
    """repeatability of candidates idx of frame q at the REP_LAGS; trees caches (xy KD-tree, z) of the strongest 300 per frame"""
    u, v, s, z, _ = C.frame(q)
    ok = idx[z[idx] < DEPTH_MAX]
    out = []
    if not len(ok):
        return [None] * len(REP_LAGS)
    Rq, tq = F.cam_pose(q); Xw = to3d(u[ok], v[ok], z[ok]) @ Rq.T + tq
    for L in REP_LAGS:
        f = q + L
        if f >= F.N:
            out.append(None); continue
        if f not in trees:
            u2, v2, s2, z2, _ = C.frame(f); j = np.flatnonzero(z2 < DEPTH_MAX)[:300]
            trees[f] = (cKDTree(np.stack([u2[j], v2[j]], 1)) if len(j) else None, z2[j])
        tree, z2 = trees[f]
        if tree is None:
            out.append(0.0); continue
        Rf, tf = F.cam_pose(f); Xc = (Xw - tf) @ Rf; zc = Xc[:, 2]; good = zc > 0.05
        pu = FX * Xc[:, 0] / np.where(good, zc, 1) + CX; pv = FY * Xc[:, 1] / np.where(good, zc, 1) + CY
        d, nn = tree.query(np.stack([pu, pv], 1), distance_upper_bound=3.0)
        hit = good & np.isfinite(d)
        hit[hit] &= np.abs(z2[nn[hit]] - zc[hit]) <= 0.05 * zc[hit]
        out.append(round(float(hit.mean()), 4))
    return out


def run_flight(fid, det, picker, K, mapmode, workers=None, save_picks=False, flight_index=0, verbose=True, matcher='nn', solver='ap3p', save_inliers=False):
    """save_inliers (needs save_picks, T59): the onplane entry of each query gets a 6th field, the PnP inliers as indices into
    the stored picks (None = no pose); off = rows and every other field unchanged"""
    if save_inliers and not save_picks:
        raise ValueError('save_inliers needs save_picks (indices point into the stored picks)')
    F = Flight(fid); C = Cands(F.slug, det); pk = parse_picker(picker); t0 = time.time()
    if C.N != F.N:
        raise RuntimeError('cache has %d frames, flight has %d' % (C.N, F.N))
    sel = {}
    for f in range(F.N):
        u, v, s, z, de = C.frame(f)
        kw = {}
        if getattr(pk, 'needs_ctx', False) or getattr(pk, 'needs_past', False): kw['ctx'] = (F, C, f)   # oracle / past-frame pickers
        if getattr(pk, 'needs_desc', False): kw['de'] = de               # descriptor-based pickers
        sel[f] = np.asarray(pk(u, v, s, z, K, **kw), int)
    MAP = {}
    for k in F.keyframes:
        u, v, s, z, de = C.frame(k)
        i = sel[k] if mapmode != 'dense' else np.flatnonzero(z < DEPTH_MAX)[:300]
        i = i[z[i] < DEPTH_MAX]; Rk, tk = F.cam_pose(k)
        MAP[k] = (to3d(u[i], v[i], z[i]) @ Rk.T + tk, de[i], np.stack([u[i], v[i]], 1))
    jobs, meta, picks, plane = [], {}, {}, {}; near_of = retrieval(C, F, mapmode)
    for q in F.queries:
        near = near_of(q); Rq, tq = F.cam_pose(q)
        P3 = np.concatenate([MAP[k][0] for k in near]); DM = np.concatenate([MAP[k][1] for k in near])
        u, v, s, z, de = C.frame(q); i = sel[q]
        if matcher == 'lg':
            mq, pairs = match_lightglue(np.stack([u[i], v[i]], 1), de[i], [(MAP[k][2], MAP[k][1]) for k in near])
            obj = np.array([MAP[near[ki]][0][pi] for ki, pi in pairs]).reshape(-1, 3)
        else:
            mq, mm = match_mutual(de[i], DM); obj = P3[mm]
        jobs.append((q, obj, np.stack([u[i][mq], v[i][mq]], 1), Rq, tq, solver) + ((np.asarray(mq, int),) if save_inliers else ()))
        meta[q] = dict(n_sel=int(len(i)), n_match=int(len(mq)))
        plane[str(q)], pl = onplane(u, v, z, i)        # R20: on-plane share of the picks, per query (rows untouched)
        if save_picks:
            picks[str(q)] = [[round(float(a), 1), round(float(b), 1)] for a, b in zip(u[i], v[i])]
            plane[str(q)] = plane[str(q)] + [pl, [round(float(x), 2) if x < DEPTH_MAX else None for x in z[i]]]   # 4th: per-pick labels, 5th: per-pick depth [m] (T33), pick order
    if verbose:
        print(fid, det, picker, K, mapmode, matcher, 'matching done, %d queries, %.0fs' % (len(jobs), time.time() - t0), flush=True)
    nw = workers or int(os.environ.get('SLURM_CPUS_PER_TASK', 0)) or max(1, (os.cpu_count() or 2) - 1)
    cv2.setNumThreads(1)
    if nw > 1:
        with Pool(nw) as P:
            res = dict(P.map(_worker, jobs, chunksize=16))
    else:
        res = dict(map(_worker, jobs))
    trees = {}; rows = []
    for q in F.queries:
        if save_inliers:
            res[q], inl = res[q]; plane[str(q)] = plane[str(q)] + [inl]      # 6th: PnP inliers as pick indices (T59)
        err, rot, ninl = res[q]; rep = repeat(F, C, q, sel[q], trees)
        for f in [f for f in trees if f < q]:
            del trees[f]
        rows.append([flight_index, q, err, rot, meta[q]['n_sel'], meta[q]['n_match'], ninl] + rep)
    if verbose:
        fails = np.mean([r[2] is None or r[2] > 25 or r[3] > 2 for r in rows])
        print(fid, det, picker, K, mapmode, matcher, 'fail@25cm/2deg %.2f %%  %.0fs' % (100 * fails, time.time() - t0), flush=True)
    return rows, picks, plane

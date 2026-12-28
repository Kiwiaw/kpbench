"""Score one picker on a frozen split (splits.json) under the kpbench protocol, with the search rules enforced.

  python -m kpbench.evaluate --picker cube0.5 [--split micro|dev_flat|dev|fresh] [--matcher lg] [--solver ap3p|ippe] [--map same|past4|ret10] [--save] [--metrics]

evaluate(picker) is the scoring function for code search (ShinkaEvolve / OpenEvolve) and tuning (Optuna).
picker = a name for kpbench.pickers.parse or a function f(u, v, s, z, K) -> indices into the candidates.
Rules (a violation raises PickerError, the candidate scores nothing):
  - indices are integers, unique, inside the candidate list
  - exactly K of them whenever the frame has >= K candidates
  - no oracle: pickers marked needs_ctx (they see true poses / other frames) are refused unless allow_oracle=True;
    needs_past pickers (dppr) get the same ctx but by contract read only the detections of earlier frames
Protocol = kpbench.bench (same map: keyframes keep the same picker's points; LightGlue by default; AP3P-RANSAC + LM;
fail = no pose, > 25 cm or > 2 deg). Only the frames a query set needs are picked (its queries and their keyframes), so
MICRO runs in about a minute on the laptop GPU. Output: fail % on the flat bin and all queries of the split, mean
repeatability at lag 5, rows per query (for paired comparisons with kpbench.stats).
--metrics appends the SUB1 candidate columns of kpbench.metrics (MCOLS) after the existing ones.
"""
import os, json, time, gzip
import numpy as np
from .data import Flight, to3d, DEPTH_MAX, slug, KMAT
from .cache import Cands, REPO
from .pickers import parse as parse_picker
from .bench import match_lightglue, match_mutual, pnp, repeat, onplane, COLS
from .splits import load as load_splits, FLAT
from .stats import fail_flags
from .metrics import query_metrics, MCOLS
from .mapmodes import near_fn, needs_all

EVAL_DIR = os.path.join(REPO, 'results', 'eval')


class PickerError(Exception):
    pass


def checked_pick(pk, u, v, s, z, de, K, ctx, allow_oracle):
    kw = {}
    if getattr(pk, 'needs_ctx', False):
        if not allow_oracle:
            raise PickerError('oracle picker (needs_ctx) not allowed')
        kw['ctx'] = ctx
    elif getattr(pk, 'needs_past', False):          # past frames' detections only (dppr): allowed, no pose / no future
        kw['ctx'] = ctx
    if getattr(pk, 'needs_desc', False):
        kw['de'] = de
    idx = np.asarray(pk(u, v, s, z, K, **kw))
    if idx.size and not np.issubdtype(idx.dtype, np.integer):
        raise PickerError('indices must be integers, got %s' % idx.dtype)
    idx = idx.astype(int).ravel()
    if len(np.unique(idx)) != len(idx):
        raise PickerError('duplicate indices')
    if len(idx) and (idx.min() < 0 or idx.max() >= len(u)):
        raise PickerError('index out of range')
    if len(idx) > K or (len(u) >= K and len(idx) != K):
        raise PickerError('picked %d, need exactly K=%d' % (len(idx), K))
    return idx


def query_sets(split):
    sp = load_splits()
    if split == 'micro':
        return {f: qs for f, qs in sp['micro'].items()}
    if split == 'dev_flat':                          # flat queries of every DEV flight: the tuning objective (Optuna)
        from .splits import flat_queries
        return {f: flat_queries(f) for f in sp['dev']}
    if split == 'fresh':                             # FRESH-1 flights, the committed frozen record (needs the fresh labels: Euler)
        return {f: None for f in json.load(open(os.path.join(REPO, 'results', 'gates', 'FRESH_set.json')))['fresh']}
    if split in ('dev', 'held_out'):
        return {f: None for f in sp[split]}          # None = every query of the flight
    raise ValueError(split)


def gt_consistent(obj, img, Rq, tq, tol=3.0):
    """-> indices of the matches (map point, query pixel) that agree with the TRUE query pose: the map point projected with
    the true pose lands within tol px of the matched pixel (tol = the RANSAC inlier threshold of bench.pnp) and lies in front
    of the camera. Toy: 40 matches, 15 project within 3 px under the true pose -> 15 indices; 0 matches -> empty."""
    if len(obj) == 0:
        return np.zeros(0, int)
    X = (np.asarray(obj, float).reshape(-1, 3) - tq) @ Rq          # world -> true camera frame (Rq = camera-to-world rotation)
    zc = X[:, 2]; ok = zc > 1e-6
    pr = (X @ KMAT.T)[:, :2] / np.where(ok, zc, 1.0)[:, None]
    return np.flatnonzero(ok & (np.linalg.norm(pr - np.asarray(img, float).reshape(-1, 2), axis=1) < tol))


def eval_flight(fid, qs, pk, K, det, matcher, allow_oracle, metrics=False, solver='ap3p', mapmode='same', map_depth=None, save_picks=False, save_inliers=False, save_gt=False):
    """map_depth (T80 honest-fill arms): f(F, k, u, v, z) -> depth used ONLY for the map points of keyframe k (>= DEPTH_MAX = no map
    point); None = true depth, rows unchanged. The picker, the query side and repeatability never see it.
    save_picks / save_inliers (T95): the fields of kpbench.run --save-picks --save-inliers (bench.run_flight): picks[q] = pixel
    positions of the picks; the onplane entry grows to 6 fields (4th per-pick plane labels, 5th per-pick depth [m], 6th PnP
    inliers as indices into the picks, None = no pose). Off = rows and every other field unchanged.
    save_gt (T99 step 4, needs save_inliers): 7th field = picks whose match agrees with the TRUE pose (gt_consistent, 3 px)."""
    if save_gt and not save_inliers:
        raise ValueError('save_gt needs save_inliers (7th field follows the inlier field)')
    if save_inliers and not save_picks:
        raise ValueError('save_inliers needs save_picks (indices point into the stored picks)')
    F = Flight(fid); C = Cands(F.slug, det)
    if C.N != F.N:
        raise RuntimeError('%s: cache has %d frames, flight has %d' % (fid, C.N, F.N))
    lab = json.load(open(os.path.join(REPO, 'results', 'labels', F.slug + '.json')))
    qs = F.queries if qs is None else qs
    near_of = near_fn(F, C, mapmode); near_q = {q: near_of(q) for q in qs}      # same | past<k> | ret<k> (kpbench.mapmodes)
    need = sorted(set(qs) | {k for q in qs for k in near_q[q]} | (set(F.keyframes) if needs_all(mapmode) else set()))
    sel, MAP = {}, {}
    for f in need:
        u, v, s, z, de = C.frame(f)
        sel[f] = checked_pick(pk, u, v, s, z, de, K, (F, C, f), allow_oracle)
    for k in need:
        if k % 10 == 0:
            u, v, s, z, de = C.frame(k); i = sel[k]; Rk, tk = F.cam_pose(k)
            if map_depth is not None: z = map_depth(F, k, u, v, z)
            i = i[z[i] < DEPTH_MAX]
            MAP[k] = (to3d(u[i], v[i], z[i]) @ Rk.T + tk, de[i], np.stack([u[i], v[i]], 1))
    rows, flat, trees, plane, picks = [], [], {}, {}, {}
    for q in qs:
        near = near_q[q]; Rq, tq = F.cam_pose(q); u, v, s, z, de = C.frame(q); i = sel[q]
        if matcher == 'lg':
            mq, pairs = match_lightglue(np.stack([u[i], v[i]], 1), de[i], [(MAP[k][2], MAP[k][1]) for k in near])
            obj = np.array([MAP[near[ki]][0][pi] for ki, pi in pairs]).reshape(-1, 3)
        else:
            mq, mm = match_mutual(de[i], np.concatenate([MAP[k][1] for k in near]))
            obj = np.concatenate([MAP[k][0] for k in near])[mm]
        img = np.stack([u[i][mq], v[i][mq]], 1)
        err, rot, ninl, sol = pnp(obj, img, Rq, tq, full=True, solver=solver)
        rep = repeat(F, C, q, i, trees)
        for f in [f for f in trees if f < q]:
            del trees[f]
        rows.append([fid, q, err, rot, int(len(i)), int(len(mq)), ninl] + rep +
                    (query_metrics(obj, img, len(mq), err, rot, sol, np.stack([u[i], v[i]], 1)) if metrics else []))
        pf = lab[str(q)].get('plane_frac'); flat.append(pf is not None and pf >= FLAT)
        plane[str(q)], pl = onplane(u, v, z, i)      # R20: [on-plane share of the picks, picks with depth, plane share of the fit set]
        if save_picks:
            picks[str(q)] = [[round(float(a), 1), round(float(b), 1)] for a, b in zip(u[i], v[i])]
            plane[str(q)] = plane[str(q)] + [pl, [round(float(x), 2) if x < DEPTH_MAX else None for x in z[i]]]
            if save_inliers:
                plane[str(q)] = plane[str(q)] + [None if sol is None else sorted(int(x) for x in np.asarray(mq, int)[sol[2]])]
            if save_gt:
                plane[str(q)] = plane[str(q)] + [sorted(int(x) for x in np.asarray(mq, int)[gt_consistent(obj, img, Rq, tq)])]
    return rows, flat, plane, picks


def evaluate(picker, split='micro', K=100, det='raco', matcher='lg', allow_oracle=False, save=False, name=None, metrics=False, solver='ap3p', mapmode='same', map_depth=None,
             save_picks=False, save_inliers=False, save_gt=False):
    pk = parse_picker(picker) if isinstance(picker, str) else picker
    t0 = time.time(); rows, flat, plane, picks = [], [], {}, {}
    for fid, qs in query_sets(split).items():
        r, fl, pl, pc = eval_flight(fid, qs, pk, K, det, matcher, allow_oracle, metrics, solver, mapmode, map_depth, save_picks, save_inliers, save_gt)
        rows += r; flat += fl; plane[fid] = pl; picks[fid] = pc
    fails = fail_flags(rows); flat = np.array(flat, bool)
    rep5 = [r[COLS.index('rep5')] for r in rows if r[COLS.index('rep5')] is not None]
    op = np.array([(plane[r[0]][str(r[1])][0] or np.nan) if plane[r[0]][str(r[1])][0] is not None else np.nan for r in rows], float)
    out = dict(picker=name or (picker if isinstance(picker, str) else getattr(picker, '__name__', 'fn')), split=split, K=K,
               det=det, matcher=matcher, map=mapmode, n=len(rows), n_flat=int(flat.sum()),
               fail_flat=round(100 * fails[flat].mean(), 3) if flat.any() else None, fail_all=round(100 * fails.mean(), 3),
               rep5=round(float(np.mean(rep5)), 4) if rep5 else None, secs=round(time.time() - t0, 1),
               onplane_all=round(float(np.nanmean(op)), 4) if np.isfinite(op).any() else None,
               onplane_flat=round(float(np.nanmean(op[flat])), 4) if flat.any() and np.isfinite(op[flat]).any() else None)
    if save:
        d = os.path.join(EVAL_DIR, split); os.makedirs(d, exist_ok=True)
        fn = os.path.join(d, '%s_%s_K%d_%s%s%s.json.gz' % (det, out['picker'], K, matcher, '' if mapmode == 'same' else '_' + mapmode, ('_m' if metrics else '') + ('_pg' if save_gt else '_p' if save_picks else '')))
        J = dict(summary=out, cols=COLS + (MCOLS if metrics else []), rows=rows, flat=flat.tolist(), onplane=plane)
        if save_picks: J['picks'] = picks                     # {flight: {query: [[u, v], ...]}}; file name gets _p, the plain rows stay
        json.dump(J, gzip.open(fn, 'wt'))
        out['saved'] = os.path.relpath(fn, REPO)
    return out, rows, flat


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--picker', required=True); ap.add_argument('--split', default='micro', choices=['micro', 'dev_flat', 'dev', 'held_out', 'fresh'])
    ap.add_argument('--K', type=int, default=100); ap.add_argument('--det', default='raco')
    ap.add_argument('--matcher', default='lg', choices=['lg', 'nn']); ap.add_argument('--save', action='store_true')
    ap.add_argument('--metrics', action='store_true'); ap.add_argument('--solver', default='ap3p', choices=['ap3p', 'ippe'])
    ap.add_argument('--save-picks', action='store_true'); ap.add_argument('--save-inliers', action='store_true'); ap.add_argument('--save-gt', action='store_true')
    ap.add_argument('--map', default='same', help='same | past<k> (k newest past keyframes) | ret<k> (retrieval top k); kpbench.mapmodes')
    a = ap.parse_args(argv)
    out, _, _ = evaluate(a.picker, a.split, a.K, a.det, a.matcher, save=a.save, metrics=a.metrics, solver=a.solver, mapmode=a.map,
                         save_picks=a.save_picks, save_inliers=a.save_inliers, save_gt=a.save_gt)
    print(json.dumps(out))


if __name__ == '__main__':
    main()

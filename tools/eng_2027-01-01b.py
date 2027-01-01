"""1 Jan 2027 engineer session, second round, MICRO (393 flat, screening). Rules: results/main/kill_lines_2027-01-01b.md (committed first).
    python tools/eng_2027-01-01b.py modes [ret10|past4] [draws]   MAIN objection 32 step 1: true pose among the top 5 pose modes?
    python tools/eng_2027-01-01b.py cand17                        SUB1: shifted-pose rate, rules 1-3 + block intervals, stored _pg rows
    python tools/eng_2027-01-01b.py rep   [ret10|past4]           SUB3: repeat5px of the query candidates in the best map keyframe
Toy (modes): hypotheses with 98, 97, 60, 19 inliers; the 97 one stands 3 cm from the 98 one -> modes 98, 60, 19."""
import os, sys, json, time, importlib.util
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from kpbench.cache import REPO, Cands
from kpbench.data import Flight, to3d, DEPTH_MAX, W, H
from kpbench.splits import load as load_splits
from kpbench.bench import KMAT
from kpbench.evaluate import gt_consistent
from kpbench.mapmodes import near_fn
from kpbench.stats import block_ids


def _imp(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


e1 = _imp('e1', 'eng_2027-01-01.py'); e30 = e1.e30
DAY = '2027-01-01'; RULES = e30.RULES; NMODES = 5; SEP = 0.25; MINVIS = 20; SPLIT = 1.19


def pose_err(R, tvec, Rq, tq):
    """R world-to-camera, tvec -> (position error cm, rotation error deg) against the true camera (Rq camera-to-world, tq centre)"""
    c = -R.T @ tvec; return float(100 * np.linalg.norm(c - tq)), float(np.degrees(np.arccos(np.clip((np.trace(R @ Rq) - 1) / 2, -1, 1))))


def hypotheses(obj, img, draws, rng, chunk=500):
    """draws of 4 matches -> AP3P pose each -> (R (h,3,3), t (h,3), inlier mask (h,n) packed, inlier count (h,), 4 indices (h,4))"""
    n = len(obj); idx = rng.integers(0, n, (draws, 4)); s = np.sort(idx, 1); idx = idx[(s[:, 1:] != s[:, :-1]).all(1)]
    o = np.ascontiguousarray(obj, np.float64); i = np.ascontiguousarray(img, np.float64); Rs, ts, keep = [], [], []
    for j, d in enumerate(idx):
        try:
            ok, rv, tv = cv2.solvePnP(o[d].reshape(-1, 1, 3), i[d].reshape(-1, 1, 2), KMAT, None, flags=cv2.SOLVEPNP_AP3P)
        except cv2.error:
            continue
        if ok and np.isfinite(rv).all() and np.isfinite(tv).all():
            Rs.append(cv2.Rodrigues(rv)[0]); ts.append(tv.ravel()); keep.append(j)
    if not Rs:
        return np.zeros((0, 3, 3)), np.zeros((0, 3)), np.zeros(0, int), idx[:0]
    Rs = np.array(Rs); ts = np.array(ts); cnt = np.zeros(len(Rs), int)
    for a in range(0, len(Rs), chunk):
        Xc = np.einsum('hij,nj->hni', Rs[a:a + chunk], o) + ts[a:a + chunk, None, :]; z = Xc[..., 2]; zs = np.where(z > 1e-6, z, 1.0)
        du = KMAT[0, 0] * Xc[..., 0] / zs + KMAT[0, 2] - i[None, :, 0]; dv = KMAT[1, 1] * Xc[..., 1] / zs + KMAT[1, 2] - i[None, :, 1]
        cnt[a:a + chunk] = ((z > 1e-6) & (du * du + dv * dv < 9.0)).sum(1)
    return Rs, ts, cnt, idx[keep]


def inliers_of(R, t, o, i):
    Xc = o @ R.T + t; z = Xc[:, 2]; zs = np.where(z > 1e-6, z, 1.0)
    return np.flatnonzero((z > 1e-6) & (np.hypot(KMAT[0, 0] * Xc[:, 0] / zs + KMAT[0, 2] - i[:, 0], KMAT[1, 1] * Xc[:, 1] / zs + KMAT[1, 2] - i[:, 1]) < 3.0))


def top_modes(obj, img, Rq, tq, draws, seed=0):
    """-> list of modes (inliers, err_cm, rot_deg, passed), best first, centres more than SEP m apart; and the number of all-true draws"""
    o = np.ascontiguousarray(obj, np.float64); i = np.ascontiguousarray(img, np.float64)
    Rs, ts, cnt, idx = hypotheses(o, i, draws, np.random.default_rng(seed)); gt = np.zeros(len(o), bool); gt[gt_consistent(o, i, Rq, tq)] = True
    alltrue = int(gt[idx].all(1).sum()) if len(idx) else 0; C = -np.einsum('hji,hj->hi', Rs, ts); left = np.ones(len(Rs), bool); out = []
    order = np.argsort(-cnt, kind='stable')
    while len(out) < NMODES and left.any():
        b = order[left[order]][0]; inl = inliers_of(Rs[b], ts[b], o, i); e = dict(inliers=int(cnt[b]), err_cm=None, rot_deg=None, passed=False)
        if len(inl) >= 6:
            try:
                rv, tv = cv2.solvePnPRefineLM(o[inl].reshape(-1, 1, 3), i[inl].reshape(-1, 1, 2), KMAT, None, cv2.Rodrigues(Rs[b])[0], ts[b].reshape(3, 1).copy())
                err, rot = pose_err(cv2.Rodrigues(rv)[0], tv.ravel(), Rq, tq)
            except cv2.error:
                err, rot = pose_err(Rs[b], ts[b], Rq, tq)
            e.update(err_cm=round(err, 1), rot_deg=round(rot, 2), passed=bool(not (err > 25 or rot > 2)))
        out.append(e); left &= np.linalg.norm(C - C[b], axis=1) > SEP
    return out, alltrue, len(Rs)


def modes(m, draws=2000):
    D = e1.load_dump(m); T = json.load(open(os.path.join(REPO, 'results', 'main', 'draws2m_micro_%s_%s.json' % (m, DAY))))['per_frame']; per = {}; t0 = time.time()
    frames = sorted(k for k, e in T.items() if not e['passed'])
    if len(frames) != 24:
        raise RuntimeError('FREEZE: %d frames fail at 2 million draws, stored 24' % len(frames))
    for k in frames:
        d = D[k]; M, at, nh = top_modes(d['obj'], d['img'], d['R'], d['t'], draws); hit = [j for j, e in enumerate(M) if e['passed']]
        per[k] = dict(n=int(len(d['obj'])), true=T[k]['true'], outvoted=bool(T[k]['inliers'] > T[k]['true']), hyps=nh, alltrue_draws=at, modes=M,
                      pass_rank=(hit[0] + 1) if hit else None, pass_inliers=M[hit[0]]['inliers'] if hit else None, mode1_inliers=M[0]['inliers'] if M else 0,
                      solver_inliers=T[k]['inliers'])
        print(k, {x: per[k][x] for x in ('true', 'outvoted', 'alltrue_draws', 'pass_rank', 'pass_inliers', 'mode1_inliers', 'solver_inliers')}, flush=True)
    E = [e for e in per.values() if e['outvoted']]; n = len(E); want = {'ret10': 24, 'past4': 23}[m]
    if n != want:
        raise RuntimeError('FREEZE: %d out-voted frames, stored %d' % (n, want))
    hit = sum(e['pass_rank'] is not None for e in E); m1 = sum(e['pass_rank'] == 1 for e in per.values())
    o = dict(map=m, draws=draws, frames=len(per), outvoted=n, top5_pass=hit, mode1_pass_all_frames=m1, pass_ranks=sorted(e['pass_rank'] for e in E if e['pass_rank']),
             frames_with_alltrue_draw=sum(e['alltrue_draws'] > 0 for e in E), top5_pass_given_alltrue_draw=sum(e['pass_rank'] is not None for e in E if e['alltrue_draws'] > 0),
             median_alltrue_draws=float(np.median([e['alltrue_draws'] for e in E])), median_mode1_inliers=float(np.median([e['mode1_inliers'] for e in E])),
             median_solver_inliers=float(np.median([e['solver_inliers'] for e in E])),
             median_pass_inliers=float(np.median([e['pass_inliers'] for e in E if e['pass_rank']])) if hit else None,
             other_frame=[dict(key=k, pass_rank=e['pass_rank']) for k, e in per.items() if not e['outvoted']], secs=round(time.time() - t0, 1), per_frame=per)
    half = (n + 1) // 2
    o['freeze'] = 'ok' if m1 <= 2 else 'BROKEN: mode 1 passes on %d frames (> 2): the loop does not reproduce the solver' % m1
    o['kill'] = ('MET in this setting: a top-5 mode passes on %d of %d out-voted frames (< %d)' if hit < half else 'NOT met in this setting: a top-5 mode passes on %d of %d out-voted frames (>= %d)') % (hit, n, half)
    return o


def cand17():
    from scipy.stats import binomtest, norm
    from kpbench.sub1_ferranti import lofo
    from kpbench.sub1 import boot_se
    from sub1_cand14_score import auroc, holm, flight_boot
    REF = {'ret10': [123, 143, 92, 101], 'past4': [187, 195, 169, 173]}; CON = [('grid', 'sd'), ('dpp0.5', 'sd')]; rng = np.random.default_rng(0); out = {}

    def rule1(D):
        fl = np.array([k[0] for d in D for k in d]); y = np.array([v[0] for d in D for v in d.values()], float)
        ln = np.log1p(np.array([v[1] for d in D for v in d.values()], float)); s = np.array([v[2] for d in D for v in d.values()], float)
        ok = y == 0; b = lofo(fl, ln[:, None], y); f = lofo(fl, np.stack([ln, s], 1), y)
        d = lambda i: auroc(-f[i], ok[i]) - auroc(-b[i], ok[i]); bs = flight_boot(fl, d, rng, 2000)
        return float(d(np.arange(len(y)))), float(np.nanquantile(bs, 0.025)), float(np.mean(bs <= 0))

    for m in ('ret10', 'past4'):
        T = {}; o = dict(per_rule={}, contrast={}); p1, p2, p3 = {}, {}, {}
        for p, ref in zip(RULES, REF[m]):
            J = e30.load(p, m, '_pg'); f = e30.fails_of(J)
            if len(J['rows']) != 393 or len(f) != ref:
                raise RuntimeError('FREEZE: %s %s %d rows, %d flat fails (stored 393, %d)' % (p, m, len(J['rows']), len(f), ref))
            V = {(r[0], r[1]): int(r[2] is not None and r[3] <= 2 and r[2] > 25) for r in J['rows']}
            T[p] = {(r[0], r[1]): ((r[0], r[1]) in f, int(r[6] or 0), 1.0 - V[(r[0], r[1])]) for r in J['rows']}
            nop = sum(r[2] is None for r in J['rows']); rot = sum(r[2] is not None and r[3] > 2 for r in J['rows']); sh = sum(V.values())
            if sh + nop + rot != len(f):
                raise RuntimeError('FREEZE: %s %s fail kinds %d + %d + %d != %d' % (p, m, sh, nop, rot, len(f)))
            o['per_rule'][p] = dict(fails=len(f), shifted=sh, rate=round(sh / 393, 4), no_pose=nop, rotation_off=rot, shifted_share_of_fails=round(sh / len(f), 3),
                                    per_flight={fl: sum(v for k, v in V.items() if k[0] == fl) for fl in sorted({k[0] for k in V})})
        for un, st in CON:
            k = '%s|%s' % (un, st); c = {}; d, lo, pv = rule1([T[un], T[st]]); p1[k] = pv; c['rule1'] = dict(dauroc=round(d, 4), lo=round(lo, 4), p=round(pv, 4))
            keys = sorted(T[un]); a = np.array([T[un][x][2] for x in keys]); b = np.array([T[st][x][2] for x in keys])
            fa = np.array([T[un][x][0] for x in keys]); fb = np.array([T[st][x][0] for x in keys])
            _, inv = np.unique(['%s:%d' % (x[0], x[1] // 20) for x in keys], return_inverse=True); z = float((a - b).mean() / boot_se(a - b, inv)); p2[k] = float(norm.sf(z))
            c['rule2'] = dict(d_rate_sd_minus_uniform=round(float((a - b).mean()), 4), z=round(z, 2), ci95_blocks=e30.boot(a - b, keys),
                              per_flight={f: round(float(np.mean([x for x, kk in zip(a - b, keys) if kk[0] == f])), 4) for f in sorted({kk[0] for kk in keys})})
            one = fa != fb; good = np.where(~fa[one], a[one], b[one]); badv = np.where(~fa[one], b[one], a[one]); win = int((good > badv).sum()); n = int((good != badv).sum())
            p3[k] = float(binomtest(win, n, alternative='greater').pvalue) if n else 1.0
            c['rule3'] = dict(n=int(one.sum()), untied=n, wins=win, share=round(win / n, 3) if n else None, p=round(p3[k], 4)); o['contrast'][k] = c
        h1, h2, h3 = holm(p1, 0.025), holm(p2, 0.025), holm(p3, 0.05)
        for k, c in o['contrast'].items():
            c['rule1']['ok'] = bool(c['rule1']['dauroc'] >= 0.01 and c['rule1']['lo'] > 0 and h1[k]); c['rule2']['ok'] = bool(c['rule2']['z'] >= 2.5 and h2[k])
            c['rule3']['ok'] = bool((c['rule3']['share'] or 0) >= 0.70 and h3[k])
        out[m] = o
    failed = ['%s %s %s' % (m, k, r) for m in ('ret10', 'past4') for k, c in out[m]['contrast'].items() for r in ('rule1', 'rule2', 'rule3') if not c[r]['ok']]
    cover = ['%s %s [%+.4f, %+.4f]' % (m, k, *c['rule2']['ci95_blocks']) for m in ('ret10', 'past4') for k, c in out[m]['contrast'].items()
             if c['rule2']['ci95_blocks'][0] <= 0 <= c['rule2']['ci95_blocks'][1]]
    out['kill'] = ('MET: %d of 12 rule cells fail (%s); rule-2 intervals covering 0: %s -> tally 0 of 15' % (len(failed), '; '.join(failed), '; '.join(cover) or 'none')) \
        if failed or cover else 'not met: rules 1-3 pass in every cell, no interval covers 0 (screening flag)'
    return out


def rep(m):
    """repeat5px per flat query: share of its candidates visible in the best map keyframe that land within 5 px of a keyframe candidate"""
    from scipy.spatial import cKDTree
    S = e1.stored_probe(m); J = e30.load('dpp0.5', m); fail = e30.fails_of(J); per = {}; DEP = {}; TREE = {}; rng = np.random.default_rng(0); t0 = time.time()
    CV = json.load(open(os.path.join(REPO, 'results', 'sub3', 'covis_micro_%s_%s.json' % (m, DAY))))['per_frame']
    for fid in load_splits()['micro']:
        F = Flight(fid); C = Cands(F.slug, 'raco'); near_of = near_fn(F, C, m)
        for q in sorted(r[1] for r in J['rows'] if r[0] == fid):
            u, v, s, z, de = C.frame(q); i = z < DEPTH_MAX; Rq, tq = F.cam_pose(q); X = to3d(u[i], v[i], z[i]) @ Rq.T + tq; n = int(i.sum()); best = None; anyv = np.zeros(n, bool)
            for k in near_of(q):
                if (fid, k) not in DEP:
                    DEP[(fid, k)] = F.depth(k)
                Rk, tk = F.cam_pose(k); Xc = (X - tk) @ Rk; zc = Xc[:, 2]; ok = zc > 1e-6; pr = (Xc @ KMAT.T)[:, :2] / np.where(ok, zc, 1.0)[:, None]
                px = np.round(pr).astype(int); ok &= (px[:, 0] >= 0) & (px[:, 0] < W) & (px[:, 1] >= 0) & (px[:, 1] < H)
                d = np.full(n, np.inf); d[ok] = DEP[(fid, k)][px[ok, 1], px[ok, 0]]; ok &= np.abs(d - zc) < 0.05 * zc; anyv |= ok
                if best is None or ok.sum() > best[0]:
                    best = (int(ok.sum()), k, pr[ok], float(np.median(zc[ok] / z[i][ok])) if ok.any() else None)
            key = '%s:%d' % (fid, q); Cq = round(float(anyv.mean()), 4) if n and best else 0.0
            if abs(Cq - CV[key]['C']) > 1e-9:
                raise RuntimeError('FREEZE: %s covisibility %.4f, stored %.4f' % (key, Cq, CV[key]['C']))
            e = dict(C=Cq, vis=best[0] if best else 0, kf=best[1] if best else None, ratio=best[3] if best else None, rep=None, chance=None, n_kf=None,
                     starved=bool(key in S and S[key]['true'] < 12), passing=(fid, q) not in fail)
            if best and best[0] >= MINVIS:
                k = best[1]
                if (fid, k) not in TREE:
                    uk, vk, sk, zk, dk = C.frame(k); j = zk < DEPTH_MAX; TREE[(fid, k)] = (cKDTree(np.stack([uk[j], vk[j]], 1)), int(j.sum()))
                tr, nk = TREE[(fid, k)]; e['n_kf'] = nk
                if nk:
                    e['rep'] = round(float((tr.query(best[2])[0] <= 5.0).mean()), 4)
                    e['chance'] = round(float((tr.query(rng.uniform([0, 0], [W, H], (2000, 2)))[0] <= 5.0).mean()), 4)
            per[key] = e
        print(fid, round(time.time() - t0), flush=True)
    keys = sorted(per, key=lambda k: (k.split(':')[0], int(k.split(':')[1]))); blk = block_ids([k.split(':')[0] for k in keys], [int(k.split(':')[1]) for k in keys])
    _, inv = np.unique(blk, return_inverse=True); nb = inv.max() + 1; pick = np.random.default_rng(0).integers(0, nb, (10000, nb))
    cmin = 0.10 if m == 'past4' else -1.0
    gA = np.array([per[k]['starved'] and per[k]['C'] >= cmin for k in keys]); gB = np.array([per[k]['passing'] for k in keys])
    want = {'ret10': (42, 301), 'past4': (80, 224)}[m]
    if (int(gA.sum()), int(gB.sum())) != want:
        raise RuntimeError('FREEZE: groups %d / %d, stored %d / %d' % (gA.sum(), gB.sum(), *want))
    has = np.array([per[k]['rep'] is not None for k in keys]); val = np.array([per[k]['rep'] if per[k]['rep'] is not None else 0.0 for k in keys])
    ch = np.array([per[k]['chance'] if per[k]['chance'] is not None else 0.0 for k in keys]); ratio = np.array([per[k]['ratio'] if per[k]['ratio'] is not None else np.nan for k in keys])

    def diff(x, a, b):
        """mean of x over group a minus group b, 20-frame block interval"""
        if a.sum() == 0 or b.sum() == 0:
            return dict(n=[int(a.sum()), int(b.sum())], d=None, ci95=None)
        sa = np.bincount(inv, x * a, nb); ca = np.bincount(inv, a.astype(float), nb); sb = np.bincount(inv, x * b, nb); cb = np.bincount(inv, b.astype(float), nb)
        with np.errstate(invalid='ignore', divide='ignore'):
            bs = sa[pick].sum(1) / ca[pick].sum(1) - sb[pick].sum(1) / cb[pick].sum(1)
        return dict(n=[int(a.sum()), int(b.sum())], mean=[round(float(x[a].mean()), 4), round(float(x[b].mean()), 4)], d=round(float(x[a].mean() - x[b].mean()), 4),
                    ci95=[round(float(np.nanpercentile(bs, 2.5)), 4), round(float(np.nanpercentile(bs, 97.5)), 4)])

    A = gA & has; B = gB & has; far = ratio > SPLIT
    o = dict(map=m, frames=len(per), starved=int(gA.sum()), passing=int(gB.sum()), left_out_under_20_visible=[int((gA & ~has).sum()), int((gB & ~has).sum())],
             all=diff(val, A, B), near_half_ratio_le_1_19=diff(val, A & ~far, B & ~far), far_half_ratio_gt_1_19=diff(val, A & far, B & far),
             chance=diff(ch, A, B), above_chance=diff(val - ch, A, B), within_passing_far_minus_near=diff(val, B & far, B & ~far),
             within_starved_far_minus_near=diff(val, A & far, A & ~far),
             median=[round(float(np.median(val[A])), 4), round(float(np.median(val[B])), 4)], median_ratio=[round(float(np.nanmedian(ratio[A])), 3), round(float(np.nanmedian(ratio[B])), 3)],
             median_visible=[float(np.median([per[k]['vis'] for k, a in zip(keys, A) if a])), float(np.median([per[k]['vis'] for k, b in zip(keys, B) if b]))],
             median_kf_candidates=[float(np.median([per[k]['n_kf'] for k, a in zip(keys, A) if a])), float(np.median([per[k]['n_kf'] for k, b in zip(keys, B) if b]))],
             secs=round(time.time() - t0, 1), per_frame=per)
    lo, hi = o['all']['ci95']
    o['kill'] = ('not met' if hi < 0 else 'MET') + ' in this setting: repeat5px starved - passing %+.4f [%+.4f, %+.4f] (20-frame blocks)' % (o['all']['d'], lo, hi)
    return o


if __name__ == '__main__':
    mode = sys.argv[1]; m = sys.argv[2] if len(sys.argv) > 2 else 'ret10'
    if mode == 'modes':
        dr = int(sys.argv[3]) if len(sys.argv) > 3 else 2000; out = modes(m, dr); name = ('main', 'modes5_micro_%s_%d' % (m, dr))
    elif mode == 'cand17':
        out = cand17(); name = ('sub1', 'cand17_read')
    else:
        out = rep(m); name = ('sub3', 'repeat5px_micro_%s' % m)
    json.dump(out, open(os.path.join(REPO, 'results', name[0], '%s_%sb.json' % (name[1], DAY)), 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'per_frame'}, indent=1))

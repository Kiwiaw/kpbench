"""Second-source recount (objections 29 / 33), 1 Jan 2027. Rule: results/main/kill_lines_2027-01-01.md (SUB2 block).
    python tools/recount_2027-01-01.py      -> results/audit/recount_2027-01-01.json
Reads the match dump (cache/match_dump_<map>.npz: map point, query pixel, confidence, true pose per frame) and recomputes, with
its own truth test, solver call and pose error (numpy + cv2 only, nothing from kpbench.bench / kpbench.evaluate / the session
scripts), the per-frame verdicts stored on 30 Dec (results/eval/micro/outlier_probe_<map>.json.gz) and today's 2-million-draw
verdicts. Not covered: the LightGlue call that produced the matches.
Toy: 70 frames, 69 verdicts equal the stored ones -> agreement 98.6 %."""
import os, sys, json, gzip
import numpy as np
import cv2
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = np.array([[320.0, 0, 320.0], [0, 320.0, 240.0], [0, 0, 1]])        # TartanAir intrinsics (640 x 480, f = 320)
HEAD = {'ret10': dict(starved=42, oracle=(25, 28), cell=3), 'past4': dict(starved=105, oracle=(28, 31), cell=7)}


def true_idx(X, px, R, t):
    """matches whose map point lands within 3 px of the pixel under the true pose (R camera-to-world, t camera centre)"""
    if len(X) == 0:
        return np.zeros(0, int)
    out = []
    for i in range(len(X)):
        c = R.T @ (X[i] - t)
        if c[2] > 1e-6 and np.hypot(320 * c[0] / c[2] + 320 - px[i, 0], 320 * c[1] / c[2] + 240 - px[i, 1]) < 3.0:
            out.append(i)
    return np.array(out, int)


def solve(X, px, R, t, seed=0, draws=2000):
    """AP3P RANSAC 3 px, confidence 0.9999, LM on the inliers; seed k > 0 = correspondences shuffled by default_rng(k) -> (pass, inliers)"""
    if len(X) < 6:
        return False, 0
    if seed:
        p = np.random.default_rng(seed).permutation(len(X)); X, px = X[p], px[p]
    X = np.ascontiguousarray(X, np.float64).reshape(-1, 1, 3); px = np.ascontiguousarray(px, np.float64).reshape(-1, 1, 2)
    try:
        cv2.setRNGSeed(seed)
        ok, rv, tv, inl = cv2.solvePnPRansac(X, px, K, None, reprojectionError=3.0, iterationsCount=draws, confidence=0.9999, flags=cv2.SOLVEPNP_AP3P)
        if not ok or inl is None or len(inl) < 6:
            return False, 0
        rv, tv = cv2.solvePnPRefineLM(X[inl.ravel()], px[inl.ravel()], K, None, rv, tv)
    except cv2.error:
        return False, 0
    Rw = cv2.Rodrigues(rv)[0]; centre = -Rw.T @ tv.ravel()
    ang = np.degrees(np.arccos(np.clip((np.trace(Rw @ R) - 1) / 2, -1, 1)))      # Rw world-to-camera, R camera-to-world: identity when equal
    return bool(np.linalg.norm(centre - t) <= 0.25 and ang <= 2.0), int(len(inl))


if __name__ == '__main__':
    out = {}; bad = []
    for m in ('ret10', 'past4'):
        d = np.load(os.path.join(REPO, 'cache', 'match_dump_%s.npz' % m)); S = json.load(gzip.open(os.path.join(REPO, 'results', 'eval', 'micro', 'outlier_probe_%s.json.gz' % m), 'rt'))['frames']
        T = json.load(open(os.path.join(REPO, 'results', 'main', 'draws2m_micro_%s_2027-01-01.json' % m)))['per_frame']
        keys = sorted({k.split('|')[0] for k in d.files}); assert set(keys) == set(S)
        agree = dict(true_count=0, base=0, oracle=0, top=0, draws2m=0, draws2m_inliers=0); n_top = 0; n_or = 0; c = dict(starved=0, base=0, oracle=0, solvable=0, draws2m=0, larger=0)
        cells = {N: [0, 0, 0] for N in (50, 100, 200)}
        for k in keys:
            X, px, cf, R, t = (d['%s|%s' % (k, x)] for x in ('obj', 'img', 'conf', 'R', 't')); s = S[k]
            ti = true_idx(X, px, R, t); agree['true_count'] += len(ti) == s['true']; c['starved'] += len(ti) < 12
            b = solve(X, px, R, t)[0]; agree['base'] += b == s['base']; c['base'] += b
            if len(ti) >= 12:
                c['solvable'] += 1; n_or += 1; o = solve(X[ti], px[ti], R, t)[0]; agree['oracle'] += o == s['oracle']; c['oracle'] += o
                p2, ni = solve(X, px, R, t, draws=2000000); agree['draws2m'] += p2 == T[k]['passed']; agree['draws2m_inliers'] += ni == T[k]['inliers']; c['draws2m'] += p2
                c['larger'] += (not p2) and ni > len(ti)
            order = np.argsort(-cf, kind='stable')
            for N in (50, 100, 200):
                j = order[:N]
                for sd in (1, 2, 3):
                    v = solve(X[j], px[j], R, t, seed=sd)[0]; n_top += 1; agree['top'] += v == s['top'][str(N)][sd]; cells[N][sd - 1] += v
        cell = max(int(np.median(v)) for v in cells.values()); n = len(keys)
        den = dict(true_count=n, base=n, oracle=n_or, top=n_top, draws2m=n_or, draws2m_inliers=n_or)
        o = dict(frames=n, counts=c, cells_seeds123={str(N): v for N, v in cells.items()}, best_cell=cell,
                 agreement={q: [agree[q], den[q], round(100 * agree[q] / den[q], 2)] for q in agree})
        h = HEAD[m]
        if c['starved'] != h['starved']: bad.append('%s starved %d, stored %d' % (m, c['starved'], h['starved']))
        if (c['oracle'], c['solvable']) != h['oracle']: bad.append('%s true-only %d of %d, stored %d of %d' % (m, c['oracle'], c['solvable'], *h['oracle']))
        if cell != h['cell']: bad.append('%s best cell %d, stored %d' % (m, cell, h['cell']))
        bad += ['%s %s agreement %.2f %%' % (m, q, v[2]) for q, v in o['agreement'].items() if v[2] < 95]
        out[m] = o
    out['kill'] = ('MET: ' + '; '.join(bad)) if bad else 'not met: every headline count exact, agreement >= 95 % in every quantity'
    os.makedirs(os.path.join(REPO, 'results', 'audit'), exist_ok=True)
    json.dump(out, open(os.path.join(REPO, 'results', 'audit', 'recount_2027-01-01.json'), 'w'), indent=1); print(json.dumps(out, indent=1))

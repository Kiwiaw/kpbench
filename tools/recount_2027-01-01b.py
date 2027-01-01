"""Second-source recount of the 1 Jan morning numbers that rest on one script each. Rule: results/main/kill_lines_2027-01-01b.md (SUB2 block).
    python tools/recount_2027-01-01b.py      -> results/audit/recount_2027-01-01b.json
Recomputed with own code (numpy + cv2 + scipy: own truth test, solver call, pose error, projection, logistic fit, bootstrap;
nothing from kpbench.bench / kpbench.evaluate / kpbench.stats / the session scripts):
  T103 medians on the frames failing at 2 million draws (from the match dump),
  T104 true-match share S: mean differences, 20-frame block intervals, rules 1-3, which cells fail (from the stored _pg rows),
  T106 covisibility C per flat query and the starved / passing counts and medians.
Not covered (read through the kpbench loaders): poses, depth maps, cached candidates, the choice of map keyframes, and the
LightGlue call behind the match dump.
Toy: 42 starved frames, stored 0 lack covisibility, recount 0, 42 of 42 per-frame C within 0.01 -> agreement 100 %."""
import os, sys, json, gzip
import numpy as np
import cv2
from scipy.optimize import minimize
from scipy.stats import rankdata, norm, binomtest
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, REPO)
from kpbench.cache import Cands
from kpbench.data import Flight
from kpbench.mapmodes import near_fn
K = np.array([[320.0, 0, 320.0], [0, 320.0, 240.0], [0, 0, 1]])        # TartanAir intrinsics (640 x 480, f = 320)
EV = os.path.join(REPO, 'results', 'eval', 'micro'); MAPS = ('ret10', 'past4'); FLIGHTS = ('hospital/P041', 'oldtown/P001'); bad = []


def rows_of(p, m, tag=''):
    return json.load(gzip.open(os.path.join(EV, 'raco_%s_K100_lg_%s%s.json.gz' % (p, m, tag)), 'rt'))


def failed(r):
    """row [flight, q, err_cm, rot_deg, ...]: no pose, position > 25 cm or rotation > 2 deg"""
    return r[2] is None or r[2] > 25 or r[3] > 2


def true_count(X, px, R, t):
    """matches whose map point lands within 3 px of the pixel under the true pose (R camera-to-world, t camera centre)"""
    n = 0
    for i in range(len(X)):
        c = R.T @ (X[i] - t)
        n += bool(c[2] > 1e-6 and np.hypot(320 * c[0] / c[2] + 320 - px[i, 0], 320 * c[1] / c[2] + 240 - px[i, 1]) < 3.0)
    return n


def solve2m(X, px, R, t):
    """AP3P RANSAC 3 px, 2 000 000 draws, seed 0, LM on the inliers -> (pass, inliers, rotation error deg)"""
    X = np.ascontiguousarray(X, np.float64).reshape(-1, 1, 3); px = np.ascontiguousarray(px, np.float64).reshape(-1, 1, 2)
    try:
        cv2.setRNGSeed(0)
        ok, rv, tv, inl = cv2.solvePnPRansac(X, px, K, None, reprojectionError=3.0, iterationsCount=2000000, confidence=0.9999, flags=cv2.SOLVEPNP_AP3P)
        if not ok or inl is None or len(inl) < 6:
            return False, 0, None
        rv, tv = cv2.solvePnPRefineLM(X[inl.ravel()], px[inl.ravel()], K, None, rv, tv)
    except cv2.error:
        return False, 0, None
    Rw = cv2.Rodrigues(rv)[0]; ang = float(np.degrees(np.arccos(np.clip((np.trace(Rw @ R) - 1) / 2, -1, 1))))
    return bool(np.linalg.norm(-Rw.T @ tv.ravel() - t) <= 0.25 and ang <= 2.0), int(len(inl)), ang


def check(name, mine, stored, tol=0.0):
    ok = mine is not None and stored is not None and abs(mine - stored) <= tol + 1e-12
    if not ok:
        bad.append('%s: recount %s, stored %s (tolerance %s)' % (name, mine, stored, tol))
    return dict(recount=mine, stored=stored, ok=bool(ok))


def t103(m, D, keys):
    St = json.load(open(os.path.join(REPO, 'results', 'main', 'draws2m_micro_%s_2027-01-01.json' % m))); F = St['failing']; sh, inl, tr, rot = [], [], [], []
    for k in keys:
        X, px, R, t = (D['%s|%s' % (k, x)] for x in ('obj', 'img', 'R', 't')); n = true_count(X, px, R, t)
        if n < 12: continue
        sh.append(n / len(X)); p, ni, ang = solve2m(X, px, R, t)
        if not p:
            inl.append(ni); tr.append(n); rot.append(ang)
    return dict(frames=check(m + ' T103 frames with >= 12 true', len(sh), St['frames']), failing=check(m + ' T103 failing at 2 million', len(inl), F['n']),
                median_inliers=check(m + ' T103 median inliers of the returned pose', float(np.median(inl)), F['median_inliers']),
                median_true=check(m + ' T103 median true matches', float(np.median(tr)), F['median_true']),
                rotation_right=check(m + ' T103 rotation right', sum(a is not None and a <= 2 for a in rot), F['rot_ok_pos_off']),
                larger=check(m + ' T103 wrong pose larger than true set', sum(a > b for a, b in zip(inl, tr)), F['wrong_consensus_larger_than_true_set']),
                median_true_share=check(m + ' T103 median true share', round(float(np.median(sh)), 4), St['median_share'], 0.005))


def auc(score, y):
    """P(score of a fail > score of a pass), ties half (Mann-Whitney)"""
    r = rankdata(score); n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def fit_predict(Xtr, ytr, Xte):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-12; A = np.hstack([np.ones((len(Xtr), 1)), (Xtr - mu) / sd]); B = np.hstack([np.ones((len(Xte), 1)), (Xte - mu) / sd])
    nll = lambda w: np.logaddexp(0, A @ w).sum() - ytr @ (A @ w) + 0.5e-3 * w @ w
    return B @ minimize(nll, np.zeros(A.shape[1]), method='BFGS').x


def holm(ps, alpha):
    out = {}; alive = True
    for j, k in enumerate(sorted(ps, key=ps.get)):
        alive = alive and ps[k] <= alpha / (len(ps) - j); out[k] = alive
    return out


def t104(m):
    St = json.load(open(os.path.join(REPO, 'results', 'sub1', 'cand16_read_2027-01-01.json')))[m]['contrast']; T = {}; o = {}; cells = {}; p1, p2, p3 = {}, {}, {}; raw = {}
    for p in ('grid', 'sd', 'dpp0.5'):
        J = rows_of(p, m, '_pg')
        T[p] = {(r[0], r[1]): (failed(r), int(r[6] or 0), len(J['onplane'][r[0]][str(r[1])][6]) / r[5] if r[5] else 0.0) for r in J['rows']}
    keys = sorted(T['sd']); blocks = {}
    for j, k in enumerate(keys):
        blocks.setdefault((k[0], k[1] // 20), []).append(j)
    B = [np.array(v) for v in blocks.values()]; rng = np.random.default_rng(1)
    for un in ('grid', 'dpp0.5'):
        k = '%s|sd' % un; s = St[k]; a = np.array([T[un][x][2] for x in keys]); b = np.array([T['sd'][x][2] for x in keys]); d = a - b
        bs = np.array([np.concatenate([d[B[i]] for i in rng.integers(0, len(B), len(B))]).mean() for _ in range(10000)]); z = d.mean() / bs.std()
        fa = np.array([T[un][x][0] for x in keys]); fb = np.array([T['sd'][x][0] for x in keys]); one = fa != fb
        good = np.where(~fa[one], a[one], b[one]); oth = np.where(~fa[one], b[one], a[one]); win = int((good > oth).sum()); nt = int((good != oth).sum())
        fl = np.array([x[0] for x in keys] * 2); y = np.concatenate([fa, fb]).astype(float); ln = np.log1p(np.array([T[q][x][1] for q in (un, 'sd') for x in keys], float))
        S = np.concatenate([a, b]); base = np.zeros(len(y)); full = np.zeros(len(y))
        for f in FLIGHTS:
            te = fl == f; base[te] = fit_predict(ln[~te, None], y[~te], ln[te, None]); full[te] = fit_predict(np.stack([ln, S], 1)[~te], y[~te], np.stack([ln, S], 1)[te])
        dd = lambda i: auc(full[i], y[i]) - auc(base[i], y[i]); dau = dd(np.ones(len(y), bool)); lo = min(dau, *(dd(fl == f) for f in FLIGHTS))
        p1[k] = 0.0 if lo > 0 else 1.0; p2[k] = float(norm.sf(z)); p3[k] = float(binomtest(win, nt, alternative='greater').pvalue) if nt else 1.0
        raw[k] = (dau, lo, z, win / nt if nt else 0.0)
        o[k] = dict(mean_diff=check('%s T104 %s mean S difference' % (m, k), round(float(d.mean()), 4), s['rule2']['d_mean'], 1e-4),
                    ci_lo=check('%s T104 %s block interval low end' % (m, k), round(float(np.percentile(bs, 2.5)), 4), s['rule2']['ci95_blocks'][0], 0.005),
                    ci_hi=check('%s T104 %s block interval high end' % (m, k), round(float(np.percentile(bs, 97.5)), 4), s['rule2']['ci95_blocks'][1], 0.005),
                    z=dict(recount=round(float(z), 2), stored=s['rule2']['z']),
                    rule3_n=check('%s T104 %s discordant frames' % (m, k), int(one.sum()), s['rule3']['n']), rule3_wins=check('%s T104 %s rule 3 wins' % (m, k), win, s['rule3']['wins']),
                    dauroc=check('%s T104 %s dAUROC' % (m, k), round(float(dau), 4), s['rule1']['dauroc'], 0.01),
                    dauroc_lo=check('%s T104 %s dAUROC lower bound' % (m, k), round(float(lo), 4), s['rule1']['lo'], 0.01))
    h1, h2, h3 = holm(p1, 0.025), holm(p2, 0.025), holm(p3, 0.05)
    for k, (dau, lo, z, share) in raw.items():
        mine = dict(rule1=bool(dau >= 0.01 and lo > 0 and h1[k]), rule2=bool(z >= 2.5 and h2[k]), rule3=bool(share >= 0.70 and h3[k]))
        for r, v in mine.items():
            cells['%s %s' % (k, r)] = dict(recount=v, stored=St[k][r]['ok'])
            if v != St[k][r]['ok']:
                bad.append('%s T104 cell %s %s: recount %s, stored %s' % (m, k, r, v, St[k][r]['ok']))
    o['cells'] = cells; o['cells_failing'] = sum(not c['recount'] for c in cells.values())
    return o


def t106(m, D, keys):
    St = json.load(open(os.path.join(REPO, 'results', 'sub3', 'covis_micro_%s_2027-01-01.json' % m))); P = St['per_frame']
    starved = {k for k in keys if true_count(*(D['%s|%s' % (k, x)] for x in ('obj', 'img', 'R', 't'))) < 12}
    passing = {'%s:%d' % (r[0], r[1]) for r in rows_of('dpp0.5', m)['rows'] if not failed(r)}; Cq = {}; DEP = {}
    for fid in FLIGHTS:
        F = Flight(fid); C = Cands(F.slug, 'raco'); near = near_fn(F, C, m)
        for q in sorted(r[1] for r in rows_of('dpp0.5', m)['rows'] if r[0] == fid):
            u, v, s, z, de = C.frame(q); g = z < 1000.0; u, v, z = u[g], v[g], z[g]; Rq, tq = F.cam_pose(q)
            Xw = np.stack([(u - 320) * z / 320, (v - 240) * z / 320, z], 0)            # 3 x n, camera frame
            Xw = Rq @ Xw + tq[:, None]; seen = np.zeros(len(z), bool)
            for k in near(q):
                if (fid, k) not in DEP:
                    DEP[(fid, k)] = F.depth(k)
                Rk, tk = F.cam_pose(k); Pc = Rk.T @ (Xw - tk[:, None]); front = Pc[2] > 1e-6; zz = np.where(front, Pc[2], 1.0)
                col = np.floor(320 * Pc[0] / zz + 320 + 0.5).astype(int); row = np.floor(320 * Pc[1] / zz + 240 + 0.5).astype(int)
                inside = front & (col >= 0) & (col <= 639) & (row >= 0) & (row <= 479); j = np.flatnonzero(inside)
                agree = np.abs(DEP[(fid, k)][row[j], col[j]] - Pc[2][j]) < 0.05 * Pc[2][j]; seen[j[agree]] = True
            Cq['%s:%d' % (fid, q)] = float(seen.mean()) if len(z) else 0.0
    per = sum((Cq[k] < 0.10) == (P[k]['C'] < 0.10) and abs(Cq[k] - P[k]['C']) <= 0.01 for k in Cq); st = [Cq[k] for k in starved]; ps = [Cq[k] for k in passing]
    agree = round(100 * per / len(Cq), 2)
    if agree < 95:
        bad.append('%s T106 per-frame agreement %.2f %%' % (m, agree))
    return dict(frames=len(Cq), per_frame_agreement=[per, len(Cq), agree], starved=check(m + ' T106 starved frames', len(st), St['starved']),
                lack_010=check(m + ' T106 starved lacking (C < 0.10)', sum(c < 0.10 for c in st), St['lack_010']),
                lack_030=check(m + ' T106 starved under 0.30', sum(c < 0.30 for c in st), St['lack_030']),
                passing=check(m + ' T106 passing frames', len(ps), St['passing']),
                median_C_starved=check(m + ' T106 median C starved', round(float(np.median(st)), 4), St['median_C_starved'], 0.005),
                median_C_passing=check(m + ' T106 median C passing', round(float(np.median(ps)), 4), St['median_C_passing'], 0.005))


if __name__ == '__main__':
    out = {}
    for m in MAPS:
        D = np.load(os.path.join(REPO, 'cache', 'match_dump_%s.npz' % m)); keys = sorted({k.split('|')[0] for k in D.files})
        out[m] = dict(T103=t103(m, D, keys), T104=t104(m), T106=t106(m, D, keys)); print(m, 'done', flush=True)
    n5 = sum(out[m]['T104']['cells_failing'] for m in MAPS)
    if n5 != 5:
        bad.append('T104 failing cells %d of 12, stored 5' % n5)
    out['T104_cells_failing'] = n5
    out['kill'] = ('MET: ' + '; '.join(bad)) if bad else 'not met: every count exact, every median and interval end inside its tolerance, per-frame agreement >= 95 %'
    os.makedirs(os.path.join(REPO, 'results', 'audit'), exist_ok=True)
    json.dump(out, open(os.path.join(REPO, 'results', 'audit', 'recount_2027-01-01b.json'), 'w'), indent=1); print(json.dumps(out, indent=1))

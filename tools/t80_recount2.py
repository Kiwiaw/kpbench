"""Second-method recount of the 11 T80 MICRO arms of 23 Dec 2026 and a redraw of their hidden sets (T97, 24 Dec 2026).
CPU only. Own code for the fail rule, the mask rule and the repeatability; from kpbench only the candidate reader (Cands) and the
flight reader (Flight, DEPTH_MAX) are used, no picker, evaluator, statistics or T80 runner code.
  python tools/t80_recount2.py        -> markdown on stdout, exit code 1 if anything differs
Plan and kill line: results/audit/t80_recount_2026-12-24.md."""
import os, sys, json, gzip, zlib
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from kpbench.cache import Cands
from kpbench.data import Flight, DEPTH_MAX

ARMS = [('el0.3s%d+nz0.05s%d+dpp0.5' % (k, k), n) for k, n in ((1, 110), (2, 120), (3, 114))] + \
       [('el0.3s%d+sd' % k, n) for k, n in ((1, 152), (2, 158), (3, 156))] + \
       [('nz0.2f+dpp0.5', 97), ('nz0.2b+dpp0.5', 88), ('nz0.1s1+dpp0.5', 101), ('nz0.1s2+dpp0.5', 94), ('nz0.1s3+dpp0.5', 101)]
REP5 = [.3205, .3200, .3202, .2907, .2915, .2903, .3561, .3583, .3647, .3650, .3642]     # published in the 23 Dec note
SEED0 = ('nz0.1+dpp0.5', 99)
K, SHARE = 100, 0.3


def load(arm):
    with gzip.open(os.path.join(REPO, 'results', 'eval', 'micro', 'raco_%s_K100_lg.json.gz' % arm), 'rt') as h:
        d = json.load(h)
    return [dict(zip(d['cols'], r)) for r in d['rows']], d['flat']


def is_fail(r):
    return r['err_cm'] is None or r['rot_deg'] is None or r['err_cm'] > 25 or r['rot_deg'] > 2


def mask(k, flight, frame, z):
    """the written rule: depends on hidden set k, flight, frame and the candidates' depths, on nothing else"""
    g = np.random.default_rng([1000 + k, zlib.crc32(('%s/%d' % (flight, frame)).encode())])
    return (g.random(len(z)) < SHARE) & (z < DEPTH_MAX)


def cam_xyz(u, v, z):
    return np.column_stack([(u - 320.0) * z / 320.0, (v - 240.0) * z / 320.0, z])


def rep5(F, C, q, idx):
    """share of the picks re-found 5 frames later: nearest of the 300 strongest candidates with depth within 3 px, depth within 5 %"""
    if q + 5 >= F.N:
        return None
    u, v, _, z, _ = C.frame(q); R, t = F.cam_pose(q); X = cam_xyz(u[idx], v[idx], z[idx]) @ R.T + t
    u2, v2, _, z2, _ = C.frame(q + 5); j = np.flatnonzero(z2 < DEPTH_MAX)[:300]
    R, t = F.cam_pose(q + 5); Y = (X - t) @ R; front = Y[:, 2] > 0.05; zz = np.where(front, Y[:, 2], 1)
    d = np.hypot((320 * Y[:, 0] / zz + 320)[:, None] - u2[j][None], (320 * Y[:, 1] / zz + 240)[:, None] - v2[j][None])
    a = d.argmin(1); ok = front & (d.min(1) < 3) & (np.abs(z2[j][a] - Y[:, 2]) <= 0.05 * Y[:, 2])
    return round(float(ok.mean()), 4)


def main():
    bad = 0; D = {}
    micro = json.load(open(os.path.join(REPO, 'splits.json')))['micro']; want = [(f, q) for f, qs in micro.items() for q in qs]
    lab = {f: json.load(open(os.path.join(REPO, 'results', 'labels', f.replace('/', '_') + '.json'))) for f in micro}
    print('| arm | rows | flat, file (labels) | fails expected | fails recounted | rep5 published | rep5 recounted (n) | match |\n|---|---|---|---|---|---|---|---|')
    for (arm, exp), pub in list(zip(ARMS, REP5)) + [(SEED0, .3646)]:
        rows, flat = load(arm); D[arm] = rows
        lf = [(lab[r['flight']][str(r['q'])].get('plane_frac') or 0) >= 0.85 for r in rows]
        n = sum(is_fail(r) for r, f in zip(rows, flat) if f); rp = [r['rep5'] for r in rows if r['rep5'] is not None]; m = float(np.mean(rp))
        good = n == exp and lf == flat and len(rows) == 393 and sum(flat) == 393 and [(r['flight'], r['q']) for r in rows] == want and abs(m - pub) < 6e-5
        bad += not good
        print('| %s%s | %d | %d (%d) | %d | %d | %.4f | %.4f (%d) | %s |' % (arm, ' (seed 0, extra)' if arm == SEED0[0] else '', len(rows), sum(flat), sum(lf), exp, n, pub, m, len(rp), 'yes' if good else 'NO'))
    print('\n| hidden set | rescued | broken | net | same queries, same order | n_sel arm / control | n_sel differs on |\n|---|---|---|---|---|---|---|')
    for k in (1, 2, 3):
        a, c = D['el0.3s%d+nz0.05s%d+dpp0.5' % (k, k)], D['el0.3s%d+sd' % k]
        same = [(r['flight'], r['q']) for r in a] == [(r['flight'], r['q']) for r in c]
        fa, fc = np.array([is_fail(r) for r in a]), np.array([is_fail(r) for r in c])
        na, nc = [np.array([r['n_sel'] for r in x]) for x in (a, c)]; bad += (not same) or bool((na != nc).any())
        print('| %d | %d | %d | %d | %s | %d-%d / %d-%d | %d |' % (k, (fc & ~fa).sum(), (fa & ~fc).sum(), (fc & ~fa).sum() - (fa & ~fc).sum(), same, na.min(), na.max(), nc.min(), nc.max(), (na != nc).sum()))
    FC = {}
    for f in micro:
        F = Flight(f); FC[f] = (F, Cands(F.slug, 'raco'))
        assert F.slug == f.replace('/', '_') and FC[f][1].N == F.N
    print('\n| hidden set | frames | hidden share mean | min | max | pooled | mean eligible | min eligible | frames < 100 eligible |\n|---|---|---|---|---|---|---|---|---|')
    allsh = []
    for k in (1, 2, 3):
        sh, el, hid, tot = [], [], 0, 0
        for f, qs in micro.items():
            F, C = FC[f]
            for fr in sorted(set(qs) | {x for q in qs for x in F.near(q)}):
                z = C.frame(fr)[3]; h = mask(k, f, fr, z); dep = int((z < DEPTH_MAX).sum())
                sh.append(h.sum() / dep); el.append(dep - int(h.sum())); hid += int(h.sum()); tot += dep
        allsh += sh
        print('| %d | %d | %.2f %% | %.2f %% | %.2f %% | %.2f %% | %.1f | %d | %d |' % (k, len(sh), 100 * np.mean(sh), 100 * min(sh), 100 * max(sh), 100 * hid / tot, np.mean(el), min(el), sum(e < K for e in el)))
    print('\nall 3 sets: mean %.2f %%, min %.2f %%, max %.2f %%, %d frame draws' % (100 * np.mean(allsh), 100 * min(allsh), 100 * max(allsh), len(allsh)))
    print('\nControl rows rebuilt from the redrawn mask (first 100 eligible by score, rep5 per query); columns = mask used for the redraw\n| control rows | mask 1 | mask 2 | mask 3 | no mask |\n|---|---|---|---|---|')
    for k in (1, 2, 3):
        hit = []
        for m in (1, 2, 3, 0):
            n = 0
            for r in D['el0.3s%d+sd' % k]:
                F, C = FC[r['flight']]; z = C.frame(r['q'])[3]; free = z < DEPTH_MAX
                if m: free = free & ~mask(m, r['flight'], r['q'], z)
                n += rep5(F, C, r['q'], np.flatnonzero(free)[:K]) == r['rep5']
            hit.append(n)
        bad += hit[k - 1] != 393
        print('| set %d | %s |' % (k, ' | '.join('%d of 393' % n for n in hit)))
    print('\nproblems: %d' % bad); return bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)

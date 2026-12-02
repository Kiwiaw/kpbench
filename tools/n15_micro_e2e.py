"""N15 read-out end to end on MICRO cache (T64 step 4) [P]: plumbing test, no claim value.

  python tools/n15_micro_e2e.py [--stride 10] [--K 400]      # prints the tables for results/sub3/n15_micro_e2e_2026-12-02.md

Real pick path: pickers.parse('dpp0.5' / 'cube0.5' / 'n15_random' / 'n15_rspread0.5') on cache/*_raco.npz, K400, frame_seed.
The laptop has no images or poses, so bench rep5 cannot run; a pose-free proxy stands in:
  rep5 proxy = share of frame f's picks whose mutual-nearest-neighbour descriptor match in frame f+1's full pool lies within 5 px.
  Toy: 400 picks, 120 mutual matches within 5 px -> 0.30.
Per-frame proxies go through tools/n15_readout.readout (frozen bootstrap settings; flight count set to the MICRO count).
Checks: (a) null = n15_random vs a second uniform draw (seed frame_seed + 1), interval must include 0;
        (b) planted +0.050 (noise sd 0.020, seed 11) on the n15_rspread arm must come back within 0.005.
"""
import argparse, copy, glob, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench import pickers
from kpbench.stats import paired_diff, block_ids
from kpbench.data import DEPTH_MAX
from n15_readout import frozen, readout, ARMS
from n15_layout_controls import kappa

PICK = dict(dpp='dpp0.5', cube='cube0.5', random='n15_random', rspread='n15_rspread0.5')
PLANT, NOISE, TOL, PX = 0.050, 0.020, 0.005, 5.0


def random2(u, v, s, z, K):
    """null arm: uniform draw like n15_random, seed frame_seed + 1 (local, not a parse() arm)"""
    ok = np.flatnonzero(z < DEPTH_MAX); rng = np.random.default_rng(pickers.frame_seed(u, v) + 1)
    return rng.permutation(ok)[:K]


def hit_mask(c, f):
    """per candidate of frame f: mutual-NN descriptor match in frame f+1 within PX pixels (picker-independent)"""
    n0, n1 = int(c['n'][f]), int(c['n'][f + 1])
    d0, d1 = (c['desc'][g, :m].astype(np.float32) for g, m in ((f, n0), (f + 1, n1)))
    d0 /= np.linalg.norm(d0, axis=1, keepdims=True) + 1e-12; d1 /= np.linalg.norm(d1, axis=1, keepdims=True) + 1e-12
    S = d0 @ d1.T; a = S.argmax(1); b = S.argmax(0); mutual = b[a] == np.arange(n0)
    du = c['u'][f, :n0] - c['u'][f + 1, a]; dv = c['v'][f, :n0] - c['v'][f + 1, a]
    return mutual & (du * du + dv * dv <= PX * PX)


def run(cache, stride, K):
    fl, qs, rep, fill = [], [], {k: [] for k in ARMS + ('random2',)}, {k: 0 for k in ARMS + ('random2',)}
    fns = dict((k, pickers.parse(v)) for k, v in PICK.items()); fns['random2'] = random2
    for p in sorted(glob.glob(os.path.join(cache, '*_raco.npz'))):
        z_ = np.load(p); c = {k: z_[k] for k in z_.files}                           # npz members reload on every access: read once
        name = os.path.basename(p)[:-9]; N = len(c['n'])
        for f in range(0, N - 1, stride):
            n = int(c['n'][f]); u, v, s, z = (c[k][f, :n].astype(float) for k in 'uvsz'); h = hit_mask(c, f)
            for k, fn in fns.items():
                i = np.asarray(fn(u, v, s, z, K)); fill[k] += len(i) == K and len(np.unique(i)) == K and bool((z[i] < DEPTH_MAX).all())
                rep[k].append(h[i].mean())
            fl.append(name); qs.append(f)
    return np.array(fl), np.array(qs), {k: np.array(x) for k, x in rep.items()}, fill


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache', default=os.path.join(ROOT, 'cache'))
    ap.add_argument('--stride', type=int, default=10); ap.add_argument('--K', type=int, default=400); a = ap.parse_args()
    fl, qs, rep, fill = run(a.cache, a.stride, a.K); F = sorted(set(fl))
    cfg = copy.deepcopy(frozen()); cfg['frames']['flights'] = len(F)                 # MICRO flight count; frozen file untouched
    b = cfg['bootstrap']; blk = block_ids(fl, qs, b['block_frames'])
    clean = readout(fl, qs, {k: rep[k] for k in ARMS}, cfg)
    noise = np.random.default_rng(11).normal(0, NOISE, len(fl)); rp = dict((k, rep[k]) for k in ARMS); rp['rspread'] = rep['rspread'] + PLANT + noise
    planted = readout(fl, qs, rp, cfg)
    print('[P] MICRO proxy, n %d frames, %d flights, stride %d, K %d; fill ok per arm %s' % (len(fl), len(F), a.stride, a.K, fill))
    m = {k: np.array([rep[k][fl == f].mean() for f in F]) for k in ARMS}
    print('| arm | picker | raw rep5 proxy (pooled) | kappa vs n15_rspread (mean of flights) | kappa range over flights |')
    print('|---|---|---|---|---|')
    for k in ('dpp', 'cube', 'rspread', 'random'):
        kp = kappa(m[k], m['rspread'])
        print('| %s | %s | %.4f | %+.4f | [%+.4f, %+.4f] |' % (k, PICK[k], rep[k].mean(), kp.mean(), kp.min(), kp.max()))
    print('per flight (n, raw dpp / cube / rspread / random):')
    for j, f in enumerate(F):
        print('  %s n %d: %s' % (f, (fl == f).sum(), ' / '.join('%.4f' % m[k][j] for k in ('dpp', 'cube', 'rspread', 'random'))))
    for nm, r in (('clean', clean), ('planted', planted)):
        print('%s: G_claim %+.4f [%+.4f, %+.4f], G_layout %+.4f [%+.4f, %+.4f] (cluster [%+.4f, %+.4f]), G_claim - G_layout %+.4f [%+.4f, %+.4f], kappa wins %d / %d, verdict %s, validity %s' % (
            nm, r['G_claim'], *r['G_claim_ci'], r['G_layout'], *r['G_layout_ci'], *r['G_layout_cluster_ci'], r['diff'], *r['diff_ci'], r['kappa_wins'], len(F), r['verdict'], r['valid']))
    rec = planted['G_layout'] - clean['G_layout']; dshift = planted['diff'] - clean['diff']
    pd = paired_diff(rp['rspread'], rep['rspread'], blk, b['n_boot'], b['seed_list'][0]); ci = (pd[1] / 100, pd[2] / 100)
    nd = paired_diff(rep['random'], rep['random2'], blk, b['n_boot'], b['seed_list'][0]); nci = (nd[1] / 100, nd[2] / 100)
    ok_rec = abs(rec - PLANT) <= TOL and ci[0] <= PLANT <= ci[1] and abs(dshift + PLANT) <= TOL
    ok_null = nci[0] <= 0 <= nci[1]; ok_fill = all(v == len(fl) for v in fill.values())
    print('planted %.3f: recovered G_layout shift %+.4f, block CI [%+.4f, %+.4f], diff shift %+.4f -> %s' % (PLANT, rec, *ci, dshift, 'ok' if ok_rec else 'NOT recovered'))
    print('null n15_random - random2: %+.4f [%+.4f, %+.4f] -> %s' % (nd[0] / 100, *nci, 'ok' if ok_null else 'FAIL'))
    print('VERDICT %s' % ('PASS' if ok_rec and ok_null and ok_fill else 'FAIL'))


if __name__ == '__main__':
    main()

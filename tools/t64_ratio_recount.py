"""SUB2 second method for the T64 plant ratio (realised / nominal 0.70 at p 0.020, 0.64 at p 0.050; n15_micro_upstream, 3 Dec).

  python tools/t64_ratio_recount.py [--cache cache] [--stride 10] [--K 400]

Method 1 (n15_micro_upstream.py): swap picks at random, recompute the hit proxy, realised = proxy after - before.
Method 2 (this file): no swapping, no proxy. Per frame count the deliverable swaps in closed form,
  k = min(m, non-hit picks, unpicked valid-depth hit candidates),  realised = k / K,
from the same picks (n15_rspread0.5) and the same hit mask. Toy: m 20, 15 non-hit picks, 12 spare hits -> k 12 -> 0.030.
PASS (written before the run): mean realised and frames-short counts equal method 1 to 4 decimals / exactly.
"""
import argparse, glob, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench import pickers
from kpbench.data import DEPTH_MAX
from n15_micro_e2e import PICK, hit_mask

M1 = {0.020: (0.0141, 159, 0.70), 0.050: (0.0321, 193, 0.64)}     # method 1, results/sub3/n15_micro_upstream_2026-12-03.md


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache', default=os.path.join(ROOT, 'cache')); ap.add_argument('--stride', type=int, default=10)
    ap.add_argument('--K', type=int, default=400); a = ap.parse_args(); fn = pickers.parse(PICK['rspread']); real = {p: [] for p in M1}
    for p in sorted(glob.glob(os.path.join(a.cache, '*_raco.npz'))):
        z_ = np.load(p); c = {k: z_[k] for k in z_.files}
        for f in range(0, len(c['n']) - 1, a.stride):
            n = int(c['n'][f]); u, v, s, z = (c[k][f, :n].astype(float) for k in 'uvsz'); h = hit_mask(c, f)
            i = np.asarray(fn(u, v, s, z, a.K)); ok = np.flatnonzero(z < DEPTH_MAX); free = np.setdiff1d(ok, i)
            nonhit, spare = int((~h[i]).sum()), int(h[free].sum())
            for pl in M1:
                m = int(round(pl * a.K)); real[pl].append(min(m, nonhit, spare) / a.K)
    ok_all = True
    print('| plant | frames | method 2 realised | method 1 | frames short (2 / 1) | ratio (2 / 1) | match |\n|---|---|---|---|---|---|---|')
    for pl, (r1, s1, q1) in M1.items():
        r = np.array(real[pl]); short = int((r < pl - 1e-12).sum()); q = r.mean() / pl
        hit = abs(round(r.mean(), 4) - r1) < 1e-9 and short == s1; ok_all &= hit
        print(f'| {pl:.3f} | {len(r)} | {r.mean():+.4f} | {r1:+.4f} | {short} / {s1} | {q:.2f} / {q1:.2f} | {"yes" if hit else "NO"} |')
    print('verdict:', 'PASS' if ok_all else 'FAIL')


if __name__ == '__main__':
    main()

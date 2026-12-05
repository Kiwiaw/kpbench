"""T33 step (SUB1, dispatch 2026-12-05): off-plane share and depth spread of the picks, dpp0.5 vs cube0.5, paired per frame on
the cached MICRO candidates (no images, poses or GPU needed; on-plane labels = bench.onplane, the same field --save-picks writes).

  python tools/t33_micro_pair.py [--K 100,400]

Per frame and arm: off = 1 - on-plane share of the picks with depth; dspan = (q90 - q10) / median of the pick depths (pickstats);
dstd = std of the pick depths in m. Paired d = dpp0.5 - cube0.5 per frame. Kill (dispatch 2026-12-05): |mean d| < SD of d over
frames (frame-to-frame spread) -> null descriptive, no full dump on Euler. Sign counts and a two-sided sign p are printed alongside.
Toy: d = +0.02, -0.01, +0.03 -> mean +0.013, SD 0.021 -> mean below spread -> null descriptive.
"""
import argparse, json, os, sys
from math import comb
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT)
from kpbench import pickers
from kpbench.bench import onplane
from kpbench.cache import Cands
from kpbench.data import DEPTH_MAX

ARMS = ('dpp0.5', 'cube0.5')


def stats(u, v, z, idx):
    """-> (off-plane share, dspan, dstd) of the picks idx; None entries when undefined"""
    on = onplane(u, v, z, idx)[0][0]; zp = z[np.asarray(idx, int)]; zp = zp[zp < DEPTH_MAX]
    if len(zp) < 3:
        return None, None, None
    q10, q50, q90 = np.percentile(zp, [10, 50, 90])
    return (None if on is None else 1 - on), (q90 - q10) / q50, float(zp.std())


def sign_p(pos, neg):
    n = pos + neg; k = min(pos, neg)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--K', default='100,400')
    ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'sub1', 't33_micro_pair_2026-12-05.md')); a = ap.parse_args()
    micro = json.load(open(os.path.join(ROOT, 'splits.json')))['micro']; fns = {n: pickers.parse(n) for n in ARMS}
    L = ['# T33 MICRO: off-plane share and depth spread, dpp0.5 vs cube0.5, paired per frame (SUB1, 2026-12-05)', '',
         'Script: tools/t33_micro_pair.py. Cached MICRO candidates (oldtown/P001 + hospital/P041 flat queries), no fail outcomes '
         '(no poses on the laptop): descriptive only, [T] for MICRO, not FRESH-1. Kill: |mean d| < SD of d -> null descriptive.', '',
         '| K | metric | frames | dpp0.5 mean | cube0.5 mean | mean d (dpp - cube) | SD of d | dpp higher / lower | sign p | kill |', '|---|---|---|---|---|---|---|---|---|---|']
    for K in map(int, a.K.split(',')):
        R = {n: [] for n in ARMS}
        for fid, qs in micro.items():
            C = Cands(fid.replace('/', '_'), 'raco')
            for q in qs:
                u, v, s, z, _ = C.frame(q)
                for n in ARMS:
                    R[n].append(stats(u, v, z, fns[n](u, v, s, z, K)))
        for j, m in enumerate(('off-plane share', 'dspan (q90-q10)/median', 'depth std m')):
            ok = [i for i in range(len(R['dpp0.5'])) if R['dpp0.5'][i][j] is not None and R['cube0.5'][i][j] is not None]
            x = np.array([R['dpp0.5'][i][j] for i in ok]); y = np.array([R['cube0.5'][i][j] for i in ok]); d = x - y
            pos, neg = int((d > 0).sum()), int((d < 0).sum()); kill = abs(d.mean()) < d.std(ddof=1)
            L.append('| %d | %s | %d | %.4f | %.4f | %+.4f | %.4f | %d / %d | %.2g | %s |' % (K, m, len(ok), x.mean(), y.mean(), d.mean(), d.std(ddof=1), pos, neg, sign_p(pos, neg), 'MET (null)' if kill else 'not met'))
    open(a.out, 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()

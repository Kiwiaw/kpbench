"""N15 sensitivity with the plant UPSTREAM of the statistic (T64 step 5) [P]: MICRO cache, rep5 proxy, no claim value.

  python tools/n15_micro_upstream.py [--stride 10] [--K 400]     # tables for results/sub3/n15_micro_upstream_2026-12-03.md

Step 4 (tools/n15_micro_e2e.py) added +0.050 to the per-frame proxy AFTER it was computed: a wiring check only. Here the plant is
in the picks: for every frame the n15_rspread0.5 pick list is edited, then the proxy is recomputed from the edited picks through
the same hit mask and the same tools/n15_readout.readout.
  plant p: swap m = round(p * K) of rspread's non-hit picks for unpicked hit candidates (valid depth, seed frame_seed + 7).
           Toy: K 400, p 0.05 -> 20 swaps -> the frame's proxy rises by 20 / 400 = 0.050 if the pool has 20 spare hits.
  neutral: swap 20 non-hit picks for 20 unpicked NON-hit candidates (layout moves, hits do not) -> expected shift 0.
Realised plant per frame = (proxy after - before), counted directly; when a frame has too few spare hits it is < p.
Checks (written before the run, dispatch 2026-12-03 13:20): recovered G_layout shift >= 90 % of the nominal plant for both sizes;
neutral null and random-vs-random2 null within +-0.001.
"""
import argparse, copy, glob, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench import pickers
from kpbench.stats import paired_diff, block_ids
from kpbench.data import DEPTH_MAX
from n15_readout import frozen, readout, ARMS
from n15_micro_e2e import PICK, random2, hit_mask

PLANTS, NEUTRAL, FLOOR, NULL_TOL = (0.020, 0.050), 20, 0.90, 0.001


def swap(i, h, ok, m, want_hit, seed):
    """replace up to m non-hit picks of i by unpicked candidates with h == want_hit (valid depth); -> new index array"""
    i = np.array(i); rng = np.random.default_rng(seed); free = np.setdiff1d(ok, i)
    src = rng.permutation(np.flatnonzero(~h[i])); dst = rng.permutation(free[h[free] == want_hit]); k = min(m, len(src), len(dst))
    i[src[:k]] = dst[:k]
    return i


def run(cache, stride, K):
    keys = ARMS + ('random2',) + tuple('p%.3f' % p for p in PLANTS) + ('neutral',)
    fl, qs, rep, valid = [], [], {k: [] for k in keys}, {k: 0 for k in keys}
    fns = dict((k, pickers.parse(v)) for k, v in PICK.items()); fns['random2'] = random2
    for p in sorted(glob.glob(os.path.join(cache, '*_raco.npz'))):
        z_ = np.load(p); c = {k: z_[k] for k in z_.files}; name = os.path.basename(p)[:-9]
        for f in range(0, len(c['n']) - 1, stride):
            n = int(c['n'][f]); u, v, s, z = (c[k][f, :n].astype(float) for k in 'uvsz'); h = hit_mask(c, f)
            ok = np.flatnonzero(z < DEPTH_MAX); sd = pickers.frame_seed(u, v) + 7; I = {k: np.asarray(fn(u, v, s, z, K)) for k, fn in fns.items()}
            for p_ in PLANTS:
                I['p%.3f' % p_] = swap(I['rspread'], h, ok, int(round(p_ * K)), True, sd)
            I['neutral'] = swap(I['rspread'], h, ok, NEUTRAL, False, sd)
            for k, i in I.items():
                valid[k] += len(np.unique(i)) == K and bool((z[i] < DEPTH_MAX).all()); rep[k].append(h[i].mean())
            fl.append(name); qs.append(f)
    return np.array(fl), np.array(qs), {k: np.array(x) for k, x in rep.items()}, valid


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache', default=os.path.join(ROOT, 'cache'))
    ap.add_argument('--stride', type=int, default=10); ap.add_argument('--K', type=int, default=400); a = ap.parse_args()
    fl, qs, rep, valid = run(a.cache, a.stride, a.K); F = sorted(set(fl))
    cfg = copy.deepcopy(frozen()); cfg['frames']['flights'] = len(F); b = cfg['bootstrap']; blk = block_ids(fl, qs, b['block_frames'])
    clean = readout(fl, qs, {k: rep[k] for k in ARMS}, cfg)
    print('[P] MICRO proxy, n %d frames, %d flights, stride %d, K %d; valid picks per arm %s' % (len(fl), len(F), a.stride, a.K, valid))
    print('clean: G_claim %+.4f, G_layout %+.4f, G_claim - G_layout %+.4f' % (clean['G_claim'], clean['G_layout'], clean['diff']))
    print('| plant | nominal | realised mean (picks) | frames short of nominal | recovered G_layout shift | recovered / nominal | diff shift | block CI of arm shift | check |')
    print('|---|---|---|---|---|---|---|---|---|')
    ok_all = all(v == len(fl) for v in valid.values())
    for k, nom in [('p%.3f' % p, p) for p in PLANTS] + [('neutral', 0.0)]:
        rp = {x: rep[x] for x in ARMS}; rp['rspread'] = rep[k]; r = readout(fl, qs, rp, cfg)
        real = rep[k] - rep['rspread']; short = int((real < nom - 1e-12).sum()); rec = r['G_layout'] - clean['G_layout']
        pd = paired_diff(rep[k], rep['rspread'], blk, b['n_boot'], b['seed_list'][0])
        good = (rec >= FLOOR * nom) if nom > 0 else abs(rec) <= NULL_TOL; ok_all &= good
        print('| %s | %.3f | %+.4f | %d of %d | %+.4f | %s | %+.4f | [%+.4f, %+.4f] | %s |' % (k, nom, real.mean(), short, len(fl), rec,
              '%.3f' % (rec / nom) if nom else 'n/a', r['diff'] - clean['diff'], pd[1] / 100, pd[2] / 100, 'ok' if good else 'FAIL'))
    nd = paired_diff(rep['random'], rep['random2'], blk, b['n_boot'], b['seed_list'][0]); gn = abs(nd[0] / 100) <= NULL_TOL; ok_all &= gn
    print('null n15_random - random2: %+.4f [%+.4f, %+.4f] -> %s' % (nd[0] / 100, nd[1] / 100, nd[2] / 100, 'ok' if gn else 'FAIL'))
    print('VERDICT %s' % ('PASS' if ok_all else 'FAIL'))


if __name__ == '__main__':
    main()

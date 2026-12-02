"""T59 null calibration: how often does the pre-registered read-out (tools/t59_readout.py) call a no-effect world significant?
Synthetic only. For each seed k: build the self-test null case (13 flights x 3 arms x 160 queries, slope 0, per-flight fail offset sd 5 pt,
all 4 bins used) with flight offsets from rng(k) and per-flight dumps from rng([i, arm]) (k = 1) or rng([k, i, arm]) (k > 1), so seed 1
reproduces the self-test null (d +0.50 [-1.53, +3.36]). Read with t59_readout.load + readout unchanged (bootstrap seed 0, 10000 draws).

  python tools/t59_null_calib.py --null-seeds 50 [--draws 10000]

Reports per seed d, CI, bins d > 0, verdict; then null mean d, share of CIs excluding 0, share PASS, spread of d across seeds.
Toy: 50 seeds, 2 CIs exclude 0 -> 4 % (a calibrated 95 % CI gives about 5 %).
"""
import argparse, os, shutil, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t59_readout as ro

ARMS = ('dpp0.5', 'cube0.5', 'dpp2d120a1')


def null_case(k, tmp, n_fl=13, n_q=160):
    """-> (d, ci, n bins d > 0, verdict) for null seed k"""
    runs, labs = os.path.join(tmp, 'runs'), os.path.join(tmp, 'labels'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(labs)
    offs = np.random.default_rng(k).normal(0, 0.05, n_fl)
    for a in ARMS:
        os.makedirs(os.path.join(runs, a))
        for i in range(n_fl):
            fl = 'syn/P%03d' % i; sl = fl.replace('/', '_'); key = [i, ARMS.index(a)] if k == 1 else [k, i, ARMS.index(a)]
            ro.synth_flight(os.path.join(runs, a, sl + '.json.gz'), os.path.join(labs, sl + '.json'), np.random.default_rng(key), fl, n_q, 0.0, (0, 1, 2, 3), offs[i])
    A, fl_, _, _, _ = ro.load(runs, ARMS, labs)
    d, per, ci, v = ro.readout(A, len(fl_), draws=ro.DRAWS)
    return d, ci, sum(p[3] is not None and p[3] > 0 for p in per), v


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--null-seeds', type=int, default=50); ap.add_argument('--draws', type=int, default=ro.DRAWS)
    a = ap.parse_args(); ro.DRAWS = a.draws; tmp = tempfile.mkdtemp(prefix='t59_null_'); R = []
    try:
        for k in range(1, a.null_seeds + 1):
            d, ci, npos, v = null_case(k, os.path.join(tmp, 'c')); R.append((k, d, ci[0], ci[1], npos, v))
            print('seed %2d  d %+.2f  CI [%+.2f, %+.2f]  bins d>0 %d/4  %s' % (k, d, ci[0], ci[1], npos, v), flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    d = np.array([r[1] for r in R]); lo = np.array([r[2] for r in R]); hi = np.array([r[3] for r in R])
    exc = (lo > 0) | (hi < 0); ps = np.array([r[5] == 'PASS' for r in R]); se = d.std(ddof=1) / np.sqrt(len(d))
    print('\nSUMMARY seeds %d draws %d' % (len(R), ro.DRAWS))
    print('null mean d %+.2f pt (SE %.2f, 95 %% [%+.2f, %+.2f]); sd %.2f; min %+.2f; max %+.2f; median %+.2f' % (
        d.mean(), se, d.mean() - 1.96 * se, d.mean() + 1.96 * se, d.std(ddof=1), d.min(), d.max(), np.median(d)))
    print('CIs excluding 0: %d of %d (%.1f %%; lo > 0: %d, hi < 0: %d); PASS: %d of %d (%.1f %%); mean CI width %.2f pt' % (
        exc.sum(), len(R), 100 * exc.mean(), (lo > 0).sum(), (hi < 0).sum(), ps.sum(), len(R), 100 * ps.mean(), (hi - lo).mean()))


if __name__ == '__main__':
    main()

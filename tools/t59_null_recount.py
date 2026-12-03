"""SUB2 second method for the T59 null calibration (results/sub1/t59_null_calib_2026-12-02.md: 2 of 50 null CIs exclude 0).
Same synthetic worlds (t59_null_calib.null_case data path: synth_flight + load), but d and the CI come from code written here,
not from t59_readout.bin_d / readout: per-flight count weights instead of concatenated rows, a weighted median, and a numpy
percentile written out by hand.

  python tools/t59_null_recount.py [--seeds 50] [--draws 10000]

Part A: the same bootstrap draws as the read-out (rng(0).integers(0, 13, 13) per draw) turned into flight weights -> CI must equal
the first method's to rounding. Part B: an independent draw stream (rng(20261203)) -> how many seeds flip (bootstrap noise).
Toy: flights drawn [0, 0, 5] -> weights w0 = 2, w5 = 1; a weighted median over obs with weights (2, 2, 1) = the plain median of the
duplicated list.
"""
import argparse, os, shutil, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t59_readout as ro
import t59_null_calib as nc

EDGES = (6, 15, 30, 60, np.inf)


def wmedian(v, w):
    """median of the list where v[i] appears w[i] times (np.median convention: mean of the two middle values if even)"""
    o = np.argsort(v, kind='stable'); v, c = v[o], np.cumsum(w[o]); N = c[-1]
    a, b = v[np.searchsorted(c, (N - 1) // 2, side='right')], v[np.searchsorted(c, N // 2, side='right')]
    return 0.5 * (a + b)


def d_weighted(n, s, y, w):
    """weighted-over-bins fail % (spread <= bin median) - fail % (spread > median); obs weight w (flight multiplicity)"""
    num = den = 0.0
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        m = (n >= lo) & (n < hi) & (w > 0)
        if not m.any():
            continue
        sb, yb, wb = s[m], y[m], w[m]; low = sb <= wmedian(sb, wb)
        if low.all() or not low.any():
            continue
        fl = 100 * (wb[low] * yb[low]).sum() / wb[low].sum(); fh = 100 * (wb[~low] * yb[~low]).sum() / wb[~low].sum(); W = wb.sum()
        num += (fl - fh) * W; den += W
    return num / den if den else np.nan


def pct(x, q):
    """linear-interpolation percentile (numpy default), written out; NaN dropped"""
    x = np.sort(x[~np.isnan(x)]); p = q / 100 * (len(x) - 1); i = int(np.floor(p)); f = p - i
    return x[i] if f == 0 else x[i] + f * (x[i + 1] - x[i])


def ci(A, n_fl, draws, seed):
    fi = A[:, 0].astype(int); rng = np.random.default_rng(seed); bs = np.empty(draws)
    for b in range(draws):
        wf = np.bincount(rng.integers(0, n_fl, n_fl), minlength=n_fl).astype(float)
        bs[b] = d_weighted(A[:, 1], A[:, 2], A[:, 3], wf[fi])
    return pct(bs, 2.5), pct(bs, 97.5)


def world(k, tmp):
    """the null_case data for seed k (unchanged generator), returned as the read-out's observation array"""
    runs, labs = os.path.join(tmp, 'runs'), os.path.join(tmp, 'labels'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(labs)
    offs = np.random.default_rng(k).normal(0, 0.05, 13)
    for a in nc.ARMS:
        os.makedirs(os.path.join(runs, a))
        for i in range(13):
            fl = 'syn/P%03d' % i; sl = fl.replace('/', '_'); key = [i, nc.ARMS.index(a)] if k == 1 else [k, i, nc.ARMS.index(a)]
            ro.synth_flight(os.path.join(runs, a, sl + '.json.gz'), os.path.join(labs, sl + '.json'), np.random.default_rng(key), fl, 160, 0.0, (0, 1, 2, 3), offs[i])
    A, fl_, _, _, _ = ro.load(runs, nc.ARMS, labs)
    return A, len(fl_)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--seeds', type=int, default=50); ap.add_argument('--draws', type=int, default=10000)
    a = ap.parse_args(); tmp = tempfile.mkdtemp(prefix='t59_rc_'); R = []
    try:
        for k in range(1, a.seeds + 1):
            A, nf = world(k, os.path.join(tmp, 'c'))
            d = d_weighted(A[:, 1], A[:, 2], A[:, 3], np.ones(len(A)))
            la, ha = ci(A, nf, a.draws, 0); lb, hb = ci(A, nf, a.draws, 20261203)
            R.append((k, d, la, ha, lb, hb))
            print('seed %2d d %+.3f  A [%+.3f, %+.3f] %s  B [%+.3f, %+.3f] %s' % (k, d, la, ha, '*' if la > 0 or ha < 0 else ' ', lb, hb,
                  '*' if lb > 0 or hb < 0 else ' '), flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    R = np.array(R); d = R[:, 1]; exA = (R[:, 2] > 0) | (R[:, 3] < 0); exB = (R[:, 4] > 0) | (R[:, 5] < 0); no1 = R[:, 0] != 1
    print('\nSUMMARY seeds %d draws %d' % (len(R), a.draws))
    print('null mean d %+.3f pt, sd %.3f, min %+.3f, max %+.3f, median %+.3f' % (d.mean(), d.std(ddof=1), d.min(), d.max(), np.median(d)))
    print('A (read-out draws): exclude 0 %d of %d, seeds %s; without seed 1: %d of %d' % (exA.sum(), len(R), R[exA, 0].astype(int).tolist(), exA[no1].sum(), no1.sum()))
    print('B (independent draws): exclude 0 %d of %d, seeds %s' % (exB.sum(), len(R), R[exB, 0].astype(int).tolist()))


if __name__ == '__main__':
    main()

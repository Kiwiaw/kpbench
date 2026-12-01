"""T59 read-out: flat fail vs inlier spread at fixed inlier count, exactly the rule in results/sub3/mediation_prereg_2026-11-26.md
(+ 30 Nov addendum). Tooling only; per-query fields come from tools/t33_readout.py (read_flight, hull_area, BINS), unchanged.

  python tools/t59_readout.py --runs <runs dir> --arms <run id>,<run id>,... [--labels <dir>]   # the one read, after the dump exists
  python tools/t59_readout.py --self-test                                                      # synthetic dumps, no data needed

Rule: flat queries (plane_frac >= 0.85), one observation = (frame, arm), arms pooled. Drop queries with n_inl < 6 or no pose (count
reported). Bins of n_inl [6,15) [15,30) [30,60) [60,inf); inside each bin split at the bin median of spread (low: <= median, high: >);
d = weighted mean over bins of fail % (low) - fail % (high), weight = observations in the bin. Toy: one bin, low 30 %, high 10 % -> +20 pt.
CI: flight-cluster bootstrap (resample flights, all arms of a flight together), 10000 draws, seed 0, 95 % percentile.
PASS: CI lower bound > 0 AND d > 0 in >= 3 of 4 bins; else KILL. A bin with no observations (or an empty low / high side) ->
NOT EVALUABLE, exit 2. In a bootstrap draw an empty bin is left out of that draw's weighted mean.
"""
import argparse, gzip, json, os, shutil, subprocess, sys, tempfile
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench.data import W, H
from t33_readout import BINS, read_flight, t59

FLAT, DRAWS, SEED = 0.85, 10000, 0


def load(runs, arms, labels):
    """-> per-observation arrays (flight index, n_inl, spread, fail), flight names, dropped count, n flat observations"""
    T = []
    for rid in arms:
        d_ = os.path.join(runs, rid)
        for fn in sorted(os.listdir(d_)):
            if fn.endswith('.json.gz'):
                lab = json.load(open(os.path.join(labels, fn[:-8] + '.json')))
                T += read_flight(os.path.join(d_, fn), {q for q, v in lab.items() if (v.get('plane_frac') or -1) >= FLAT})
    X = [t for t in T if t[5] is not None and t[5] >= BINS[0] and t[6] is not None]
    fl = sorted(set(t[0] for t in T)); fi = {f: i for i, f in enumerate(fl)}
    A = np.array([(fi[t[0]], t[5], t[6], t[2]) for t in X], float).reshape(-1, 4)
    return A, fl, len(T) - len(X), len(T), T


def bin_d(n, s, y):
    """-> per bin (n, fail % low, fail % high, d) with None where the bin or one side is empty; weighted d over filled bins"""
    per, num, den = [], 0.0, 0
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        m = (n >= lo) & (n < hi)
        if not m.any():
            per.append((0, None, None, None)); continue
        sb, yb = s[m], y[m]; low = sb <= np.median(sb)
        if low.all() or not low.any():
            per.append((int(m.sum()), None, None, None)); continue
        fl_, fh = 100 * yb[low].mean(), 100 * yb[~low].mean(); per.append((int(m.sum()), fl_, fh, fl_ - fh))
        num += (fl_ - fh) * m.sum(); den += m.sum()
    return (num / den if den else None), per


def readout(A, n_fl, draws=DRAWS, seed=SEED):
    """-> d, per-bin list, CI (lo, hi), verdict string ('PASS' / 'KILL' / 'NOT EVALUABLE: ...')"""
    d, per = bin_d(A[:, 1], A[:, 2], A[:, 3])
    bad = [i for i, p in enumerate(per) if p[3] is None]
    if bad:
        return d, per, (None, None), 'NOT EVALUABLE: bin %s empty or one-sided' % ', '.join('[%g,%g)' % (BINS[i], BINS[i + 1]) for i in bad)
    rows = [np.flatnonzero(A[:, 0] == f) for f in range(n_fl)]; rng = np.random.default_rng(seed); bs = np.empty(draws)
    for b in range(draws):
        ix = np.concatenate([rows[f] for f in rng.integers(0, n_fl, n_fl)]); B = A[ix]
        v = bin_d(B[:, 1], B[:, 2], B[:, 3])[0]; bs[b] = np.nan if v is None else v
    lo, hi = np.nanpercentile(bs, [2.5, 97.5]); npos = sum(p[3] > 0 for p in per)
    return d, per, (float(lo), float(hi)), 'PASS' if lo > 0 and npos >= 3 else 'KILL'


def report(A, fl, drop, n_flat, arms):
    d, per, ci, v = readout(A, len(fl))
    L = ['T59 read: arms %s, %d flights, %d flat observations, %d dropped (n_inl < 6 or no pose), %d used' % (','.join(arms), len(fl), n_flat, drop, len(A)), '',
         '| n_inl bin | n | fail % low spread | fail % high spread | d pt |', '|---|---|---|---|---|']
    for (lo, hi), p in zip(zip(BINS[:-1], BINS[1:]), per):
        f = lambda x: 'n/a' if x is None else '%.2f' % x
        L.append('| [%g, %g) | %d | %s | %s | %s |' % (lo, hi, p[0], f(p[1]), f(p[2]), 'n/a' if p[3] is None else '%+.2f' % p[3]))
    L += ['', 'd = %s pt, 95 %% CI %s (flight bootstrap %d draws, seed %d), bins with d > 0: %d of 4' % (
        'n/a' if d is None else '%+.2f' % d, 'n/a' if ci[0] is None else '[%+.2f, %+.2f]' % ci, DRAWS, SEED, sum(p[3] is not None and p[3] > 0 for p in per)),
        'VERDICT: ' + v]
    return v, L


def synth_flight(path, lab_path, rng, flight, n_q, slope, bins_used, f_off):
    """one synthetic dump file in the kpbench.run --save-picks --save-inliers format + its labels file.
    spread ~ U(0.1, 0.9) planted exactly (inlier rectangle corners), fail prob = 0.3 + f_off - slope * (spread - 0.5); 5 % no-pose queries,
    10 % non-flat queries; n_inl drawn from the bins in bins_used"""
    rows, op, pk, lab = [], {}, {}, {}
    for q in range(n_q):
        lab[str(q)] = dict(plane_frac=0.95 if rng.random() > 0.1 else 0.5)
        picks = np.stack([rng.uniform(0, W, 100), rng.uniform(0, H, 100)], 1); z = np.linspace(5, 15, 100).tolist()
        if rng.random() < 0.05:                                            # no pose: < 6 inliers, inliers None
            rows.append([flight, q, None, None, 100, 20, 3, 0.5, 0.4, 0.6]); op[str(q)] = [0.9, 100, 0.9, [1] * 100, z, None]
            pk[str(q)] = picks.round(2).tolist(); continue
        b = bins_used[rng.integers(len(bins_used))]; n = int(rng.integers(BINS[b], min(BINS[b + 1], 100)))
        s = rng.uniform(0.1, 0.9); w = s * W; x0 = rng.uniform(0, W - w)
        picks[:4] = [[x0, 0], [x0 + w, 0], [x0 + w, H], [x0, H]]
        picks[4:n] = np.stack([rng.uniform(x0, x0 + w, n - 4), rng.uniform(0, H, n - 4)], 1)
        bad = rng.random() < np.clip(0.3 + f_off - slope * (s - 0.5), 0, 1)
        rows.append([flight, q, 100.0 if bad else 1.0, 0.1, 100, 60, n, 0.5, 0.4, 0.6])
        op[str(q)] = [0.9, 100, 0.9, [1] * 100, z, list(range(n))]; pk[str(q)] = picks.tolist()
    json.dump(dict(flight=flight, rows=rows, onplane=op, picks=pk), gzip.open(path, 'wt')); json.dump(lab, open(lab_path, 'w'))


def self_test():
    """(a) planted trend must PASS, (b) null must not PASS, (c) empty bin -> NOT EVALUABLE exit 2; all through the CLI"""
    tmp = tempfile.mkdtemp(prefix='t59_ro_'); arms = ('dpp0.5', 'cube0.5', 'dpp2d120a1'); out, ok = [], True
    cases = (('a_planted', 0.4, (0, 1, 2, 3), lambda c, v: c == 0 and v == 'PASS'),
             ('b_null', 0.0, (0, 1, 2, 3), lambda c, v: c == 0 and v == 'KILL'),
             ('c_emptybin', 0.4, (0, 1, 2), lambda c, v: c == 2 and v.startswith('NOT EVALUABLE')))
    try:
        for name, slope, bu, want in cases:
            rng = np.random.default_rng(1); runs = os.path.join(tmp, name, 'runs'); labs = os.path.join(tmp, name, 'labels'); os.makedirs(labs)
            offs = rng.normal(0, 0.05, 13)                                  # 13 flights (FRESH-1 size), per-flight fail offset
            for a in arms:
                os.makedirs(os.path.join(runs, a))
                for i in range(13):
                    fl = 'syn/P%03d' % i; sl = fl.replace('/', '_')
                    synth_flight(os.path.join(runs, a, sl + '.json.gz'), os.path.join(labs, sl + '.json'), np.random.default_rng([i, arms.index(a)]), fl, 160, slope, bu, offs[i])
            r = subprocess.run([sys.executable, os.path.abspath(__file__), '--runs', runs, '--arms', ','.join(arms), '--labels', labs], capture_output=True, text=True)
            v = next((l[9:] for l in r.stdout.splitlines() if l.startswith('VERDICT: ')), 'no verdict: ' + r.stderr[-300:])
            good = want(r.returncode, v); ok = ok and good
            out += ['## %s (planted slope %.1f -> about %+.0f pt between bin halves; bins used %s)' % (name, slope, 100 * slope * 0.4, list(bu)), ''] + \
                   [l for l in r.stdout.splitlines()] + ['', 'exit %d -> %s' % (r.returncode, 'OK' if good else 'WRONG'), '']
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out.append('SELF-TEST: %s' % ('PASS' if ok else 'FAIL'))
    return ok, out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--self-test', action='store_true'); ap.add_argument('--runs'); ap.add_argument('--arms')
    ap.add_argument('--labels', default=os.path.join(ROOT, 'results', 'labels')); a = ap.parse_args()
    if a.self_test:
        ok, L = self_test(); print('\n'.join(L)); sys.exit(0 if ok else 1)
    arms = a.arms.split(','); A, fl, drop, n_flat, T = load(a.runs, arms, a.labels); v, L = report(A, fl, drop, n_flat, arms)
    d0, d1 = t59(T)[0], bin_d(A[:, 1], A[:, 2], A[:, 3])[0]                # cross-check: same point estimate as tools/t33_readout.py
    assert (d0 is None and d1 is None) or abs(d0 - d1) < 1e-9, (d0, d1)
    print('\n'.join(L)); sys.exit(2 if v.startswith('NOT EVALUABLE') else 0)


if __name__ == '__main__':
    main()

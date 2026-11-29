"""One read-out script for T33 (SUB1) and T59 (SUB3) from a picks + inliers dump (dispatch 2026-11-29). Tooling only.

  python tools/t33_readout.py --selftest                     # synthetic dump with planted values (no data needed)
  python tools/t33_readout.py --dump-check [--flight hospital/P041] [--picker dpp0.5]   # format check on one placeholder-pose dump, no value printed
  python tools/t33_readout.py --runs <dir> --arms <run id>,<run id>,... [--out md]     # the read (first arm = reference); only after the dump exists

Column spec: results/sub1/t33_readout_spec.md. Rules: results/sub1/onplane_readout_prereg_2026-11-26.md (T33) and
results/sub3/mediation_prereg_2026-11-26.md (T59). A dump = kpbench.run --save-picks --save-inliers: per flight file with
rows, picks {q: [[u, v], ...]} and onplane {q: [on share, n with depth, fit share, labels, depths, inlier pick indices]}.
Per flat query: off, dspan (kpbench.pickarms.query_fields, unchanged), n_inl (row), spread = convex-hull area of the inlier
pixels / image area. Toy: inliers at the 4 corners of the left image half -> 320 x 480 / (640 x 480) = 0.5.
T59: inside each n_inl bin [6,15) [15,30) [30,60) [60,inf) split at the bin median of spread; d = weighted mean over bins of
fail % (low spread) - fail % (high spread). Toy: one bin, low 30 % and high 10 % -> d = +20 pt (wider spread fails less).
"""
import argparse, gzip, json, os, shutil, subprocess, sys, tempfile
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT)
from kpbench.data import W, H
from kpbench.pickarms import query_fields

BINS = (6, 15, 30, 60, np.inf)
COLS = ('flight', 'q', 'fail', 'off', 'dspan', 'n_inl', 'spread')


def hull_area(P):
    """area of the convex hull of 2D points (monotone chain + shoelace); < 3 distinct points -> 0"""
    P = sorted(set(map(tuple, np.asarray(P, float).tolist())))
    if len(P) < 3:
        return 0.0
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def half(pts):
        h = []
        for p in pts:
            while len(h) >= 2 and cr(h[-2], h[-1], p) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    hp = half(P) + half(P[::-1]); x = np.array(hp)
    return 0.5 * abs(float(np.dot(x[:, 0], np.roll(x[:, 1], -1)) - np.dot(x[:, 1], np.roll(x[:, 0], -1))))


def read_flight(path, flat=None):
    """one dump file -> rows of COLS for its (flat) queries; fail = no pose or > 25 cm or > 2 deg; spread None without a pose"""
    j = json.load(gzip.open(path, 'rt')); op, pk = j.get('onplane') or {}, j.get('picks') or {}; out = []
    assert op and pk, '%s: no picks dump' % path
    for r in j['rows']:
        q = str(r[1])
        if flat is not None and q not in flat:
            continue
        e = op.get(q); off, _, dspan = query_fields(e); idx = e[5] if e is not None and len(e) >= 6 else None
        spread = hull_area(np.asarray(pk[q], float)[idx]) / (W * H) if idx else None
        out.append((r[0], r[1], int(r[2] is None or r[3] is None or r[2] > 25 or r[3] > 2), off, dspan, r[6], spread))
    return out


def arm_summary(T):
    """rows of one arm -> per-flight means, then the mean over flights (flight = unit), plus n and dropped counts"""
    fl = sorted(set(t[0] for t in T)); S = {}
    for k, c in (('off', 3), ('dspan', 4), ('n_inl', 5), ('spread', 6)):
        m = [np.mean([t[c] for t in T if t[0] == f and t[c] is not None]) for f in fl if any(t[0] == f and t[c] is not None for t in T)]
        S[k] = float(np.mean(m)) if m else None; S['drop_' + k] = sum(t[c] is None for t in T)
    S.update(n=len(T), flights=len(fl), fail=100 * float(np.mean([t[2] for t in T])))
    return S


def t59(T):
    """-> d in points, per-bin (n, fail low, fail high, d), observations dropped (n_inl < 6 or no spread)"""
    X = [t for t in T if t[5] is not None and t[5] >= BINS[0] and t[6] is not None]; per = []; num = den = 0.0
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        B = [t for t in X if lo <= t[5] < hi]
        if len(B) < 2:
            per.append((len(B), None, None, None)); continue
        med = np.median([t[6] for t in B]); L = [t[2] for t in B if t[6] <= med]; Hh = [t[2] for t in B if t[6] > med]
        if not L or not Hh:
            per.append((len(B), None, None, None)); continue
        d = 100 * (np.mean(L) - np.mean(Hh)); per.append((len(B), 100 * np.mean(L), 100 * np.mean(Hh), d)); num += d * len(B); den += len(B)
    return (num / den if den else None), per, len(T) - len(X)


def synth(path, rng, n_q, off, half_w, fail_lo, fail_hi, flight='syn/P000'):
    """write a synthetic dump file: planted off share, inlier hull = rectangle of width half_w * W (spread = half_w or half_w / 2 by
    query parity, so the median split is known), fail rate fail_lo on the narrow half and fail_hi on the wide half, n_inl 40"""
    rows, op, pk = [], {}, {}
    for q in range(n_q):
        wide = q % 2 == 1; w = half_w * W * (1.0 if wide else 0.5)
        box = np.array([[0, 0], [w, 0], [w, H], [0, H]], float); inner = np.stack([rng.uniform(0, w, 36), rng.uniform(0, H, 36)], 1)
        rest = np.stack([rng.uniform(0, W, 60), rng.uniform(0, H, 60)], 1); picks = np.concatenate([box, inner, rest])
        lab = [1] * 100; n_off = int(round(off * 100))
        for i in rng.choice(100, n_off, replace=False):
            lab[i] = 0
        z = np.linspace(5, 15, 100)                                    # q10 6, q50 10, q90 14 -> dspan 0.8
        bad = rng.random() < (fail_hi if wide else fail_lo)
        rows.append([flight, q, 100.0 if bad else 1.0, 0.1, 100, 60, 40, 0.5, 0.4, 0.6])
        op[str(q)] = [1 - n_off / 100, 100, 0.9, lab, z.tolist(), list(range(40))]; pk[str(q)] = picks.round(2).tolist()
    json.dump(dict(flight=flight, rows=rows, onplane=op, picks=pk), gzip.open(path, 'wt'))


def selftest():
    tmp = tempfile.mkdtemp(prefix='t33_ro_'); rng = np.random.default_rng(0); ok = True
    L = ['| arm | planted off | read off | planted dspan | read dspan | planted spread (mean of narrow, wide) | read spread | planted n_inl | read | planted T59 d pt | read d | verdict |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    try:
        for name, off, hw, flo, fhi in (('A', 0.20, 0.50, 0.30, 0.10), ('B', 0.40, 0.80, 0.20, 0.20)):
            p = os.path.join(tmp, name + '.json.gz'); synth(p, rng, 4000, off, hw, flo, fhi); T = read_flight(p); S = arm_summary(T); d, per, drop = t59(T)
            sp = hw * 0.75; good = abs(S['off'] - off) < 1e-9 and abs(S['dspan'] - 0.8) < 0.01 and abs(S['spread'] - sp) < 1e-6 and S['n_inl'] == 40 \
                and abs(d - 100 * (flo - fhi)) < 3.0 and drop == 0 and per[2][0] == 4000
            ok = ok and good
            L.append('| %s | %.2f | %.4f | 0.80 | %.4f | %.4f | %.4f | 40 | %.0f | %+.0f | %+.2f | %s |' % (name, off, S['off'], S['dspan'], sp, S['spread'], S['n_inl'], 100 * (flo - fhi), d, 'PASS' if good else 'FAIL'))
        ok = ok and abs(hull_area([[0, 0], [320, 0], [320, 480], [0, 480], [100, 100]]) / (W * H) - 0.5) < 1e-12 and hull_area([[1, 1], [2, 2]]) == 0.0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return ok, L


def dump_check(flight, picker, K=100):
    """make one placeholder-pose dump (as tools/inlier_smoke.py) and count the queries where every column can be read; prints no value"""
    tmp = tempfile.mkdtemp(prefix='t33_ro_dump_'); sl = flight.replace('/', '_'); env = dict(os.environ, KPBENCH_DATA=os.path.join(tmp, 'data'), KPBENCH_RESULTS=os.path.join(tmp, 'results'))
    try:
        os.environ.update(KPBENCH_DATA=env['KPBENCH_DATA'], KPBENCH_RESULTS=env['KPBENCH_RESULTS'])
        from kpbench import data
        from kpbench.run import run_id
        N = len(np.load(os.path.join(ROOT, 'cache', sl + '_raco.npz'))['n']); e, t = flight.split('/')
        fd = os.path.join(tmp, 'data', data.CANDIDATES[e][0].format(t=t)); os.makedirs(os.path.join(fd, 'depth_left'))
        np.savetxt(os.path.join(fd, 'pose_left.txt'), np.tile([0, 0, 0, 0, 0, 0, 1.0], (N, 1)))
        for f in range(N):
            open(os.path.join(fd, 'depth_left', '%06d_left_depth.npy' % f), 'wb').close()
        r = subprocess.run([sys.executable, '-m', 'kpbench.run', '--det', 'raco', '--picker', picker, '--K', str(K), '--map', 'same', '--flights', flight,
                            '--matcher', 'lg', '--tag', 'ro', '--save-picks', '--save-inliers'], cwd=ROOT, env=env, capture_output=True, text=True)
        if r.returncode:
            return False, 'RUN FAILED: ' + r.stderr[-400:]
        T = read_flight(os.path.join(tmp, 'results', 'runs', run_id('raco', picker, K, 'same', 'ro', 'lg'), sl + '.json.gz'))
        posed = [t for t in T if t[5] is not None and t[5] >= BINS[0]]; full = sum(all(x is not None for x in t[3:]) for t in posed)
        fin = sum(t[6] is not None and 0 <= t[6] <= 1 for t in posed); d, per, drop = t59(T)
        ok = len(T) > 0 and fin == len(posed) and sum(t[3] is not None for t in T) == len(T)
        return ok, '%s %s K%d lg, placeholder poses: %d queries read, off present %d, dspan present %d, with >= 6 inliers %d, spread in [0, 1] %d of %d, all 4 columns %d of %d, T59 bins filled %d of 4, dropped from T59 %d' % (
            flight, picker, K, len(T), sum(t[3] is not None for t in T), sum(t[4] is not None for t in T), len(posed), fin, len(posed), full, len(posed), sum(p[3] is not None for p in per), drop)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--selftest', action='store_true'); ap.add_argument('--dump-check', action='store_true')
    ap.add_argument('--flight', default='hospital/P041'); ap.add_argument('--picker', default='dpp0.5'); ap.add_argument('--runs'); ap.add_argument('--arms'); ap.add_argument('--out')
    a = ap.parse_args()
    if a.runs:                                                          # the read: descriptive table per arm; intervals stay in kpbench.pickarms / the preregs
        L = ['| arm | flights | n flat | flat fail % | off | dspan | n_inl | spread | T59 d pt | dropped (off / spread / T59) |', '|---|---|---|---|---|---|---|---|---|---|']
        for rid in a.arms.split(','):
            d_ = os.path.join(a.runs, rid); T = []
            for fn in sorted(os.listdir(d_)):
                if fn.endswith('.json.gz'):
                    lab = json.load(open(os.path.join(ROOT, 'results', 'labels', fn[:-8] + '.json')))
                    T += read_flight(os.path.join(d_, fn), {q for q, v in lab.items() if (v.get('plane_frac') or -1) >= 0.85})
            S = arm_summary(T); d, per, drop = t59(T)
            L.append('| %s | %d | %d | %.2f | %.4f | %.4f | %.1f | %.4f | %s | %d / %d / %d |' % (rid, S['flights'], S['n'], S['fail'], S['off'], S['dspan'], S['n_inl'], S['spread'], '%+.2f' % d if d is not None else 'n/a', S['drop_off'], S['drop_spread'], drop))
        print('\n'.join(L))
        if a.out:
            open(a.out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
        return
    ok, T = selftest()
    L = ['# T33 / T59 read-out script: self-test and dump format check (SUB1, 2026-11-29). Tooling only, no SUB1 metric reopened.', '',
         'Script: tools/t33_readout.py. Column spec: results/sub1/t33_readout_spec.md.', '',
         '## Synthetic self-test (2 arms x 4000 queries, planted values)', ''] + T
    L += ['', 'Self-test: %s (rule: off and spread exact, dspan within 0.01, n_inl exact, T59 d within 3 pt of the planted gap, hull toy = 0.5).' % ('PASS' if ok else 'FAIL -> T33 back to OPEN, T59 stays blocked')]
    if a.dump_check and ok:
        ok2, msg = dump_check(a.flight, a.picker); ok = ok and ok2
        L += ['', '## Dump format check (counts only; placeholder poses, so no value is printed or kept)', '', msg, '', 'Dump check: %s' % ('PASS' if ok2 else 'FAIL')]
    print('\n'.join(L[4:]))
    open(os.path.join(ROOT, 'results', 'sub1', 't33_readout_selftest.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()

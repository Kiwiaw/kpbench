"""T65 step 1 (MAIN, dispatch 2026-12-15 11:15): picker-stage CPU time per frame for the 4 board pickers at K100.

  python tools/t65_cpu_timing.py [--K 100] [--frames 480] [--reps 3] [--out results/main/t65_cpu_timing.md]

Same method as tools/select_time.py (picker call only: no detector, matcher or pose; pickers interleaved per frame so every
picker sees the same frames under the same load; fastest of --reps repeats per frame), but over every cached raco flight
(queries f % 10 != 0, evenly strided down to --frames) and with grid and sd added. dpplazy0.5 is timed too: it returns the
dpp0.5 picks (T65 step 1b, 60/60 MICRO frames) with a cheaper update, so it is the fair cost of the 192/1813 row.
Reported per picker: median, 10th / 90th percentile and IQR over frames, the range of per-flight medians, and the ratio of
medians to grid (min-max over flights). Toy: frames taking 1, 2, 9 ms -> median 2 ms; if grid takes 1 ms, ratio 2x.
Kill (dispatch): dpp0.5 median > 2x grid -> cost is a paper limitation and cube0.5 is named the cheap option. Tag [P]
(laptop CPU, numpy, cached candidates only).
"""
import argparse, glob, os, platform, sys, time
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, ROOT)
from kpbench.pickers import parse                                              # noqa: E402

NAMES = ('dpp0.5', 'dpplazy0.5', 'cube0.5', 'grid', 'sd')
KF = 10


def frames(n_max):
    """(flight, u, v, s, z) for the query frames of every cached raco flight, strided evenly to at most n_max"""
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'cache', '*_raco.npz'))):
        C = np.load(p); fl = os.path.basename(p)[:-len('_raco.npz')]
        out += [(fl,) + tuple(C[k][f, :int(C['n'][f])].astype(np.float64) for k in 'uvsz') for f in range(len(C['n'])) if f % KF]
    return out[::max(1, len(out) // n_max)][:n_max]


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--K', type=int, default=100); ap.add_argument('--frames', type=int, default=480)
    ap.add_argument('--reps', type=int, default=3); ap.add_argument('--out', default=os.path.join('results', 'main', 't65_cpu_timing.md'))
    a = ap.parse_args(argv); F = frames(a.frames); pk = {p: parse(p) for p in NAMES}
    for p in NAMES:
        pk[p](*F[0][1:], a.K)                                                   # warm-up, not timed
    T = {p: np.empty(len(F)) for p in NAMES}; same = 0
    for i, (fl, u, v, s, z) in enumerate(F):
        picks = {}
        for p in NAMES:
            best = np.inf
            for _ in range(a.reps):
                t0 = time.perf_counter(); idx = pk[p](u, v, s, z, a.K); best = min(best, time.perf_counter() - t0)
            assert len(idx) == min(a.K, len(u)), (p, fl, len(idx)); T[p][i] = 1e3 * best; picks[p] = idx
        same += set(map(int, picks['dpp0.5'])) == set(map(int, picks['dpplazy0.5']))
    fl = np.array([f[0] for f in F]); fls = sorted(set(fl)); nc = [len(f[1]) for f in F]
    med = {p: float(np.median(T[p])) for p in NAMES}
    fm = {p: [float(np.median(T[p][fl == f])) for f in fls] for p in NAMES}
    L = ['# T65 step 1: picker-stage CPU time per frame, K%d, %d frames of %d cached flights [P]' % (a.K, len(F), len(fls)), '',
         'tools/t65_cpu_timing.py (dispatch 2026-12-15 11:15 MAIN). Picker call only, fastest of %d repeats, pickers interleaved per frame. '
         'Flights: %s (raco candidates, query frames f %% 10 != 0, evenly strided). Candidates per frame: median %d (min %d, max %d). '
         'Machine: %s, %d logical cores, numpy %s, Python %s.' % (a.reps, ', '.join('%s %d' % (f, (fl == f).sum()) for f in fls),
         np.median(nc), min(nc), max(nc), platform.processor() or platform.machine(), os.cpu_count(), np.__version__, platform.python_version()), '',
         '| picker | board flat fail (of 1813) | median ms | p10 ms | p90 ms | IQR ms | per-flight medians ms (min-max) | median / grid | per-flight ratio to grid (min-max) |',
         '|---|---|---|---|---|---|---|---|---|']
    board = {'dpp0.5': '192 (10.6 %)', 'dpplazy0.5': '192 (same picks)', 'cube0.5': '227 (12.5 %)', 'grid': '247 (13.6 %)', 'sd': '295 (16.3 %)'}
    for p in NAMES:
        q10, q25, q75, q90 = np.percentile(T[p], [10, 25, 75, 90]); r = [x / g for x, g in zip(fm[p], fm['grid'])]
        L.append('| %s | %s | %.3f | %.3f | %.3f | %.3f | %.3f-%.3f | %.2fx | %.2fx-%.2fx |' % (p, board[p], med[p], q10, q90, q75 - q25,
                 min(fm[p]), max(fm[p]), med[p] / med['grid'], min(r), max(r)))
    k = med['dpp0.5'] > 2 * med['grid']; kl = med['dpplazy0.5'] > 2 * med['grid']
    L += ['', 'dpplazy0.5 returned the dpp0.5 pick set on %d of %d frames.' % (same, len(F)), '',
          'Kill check (dispatch: dpp0.5 > 2x grid -> cost is a limitation, cube0.5 named the cheap option): dpp0.5 %.1fx grid -> %s; '
          'dpplazy0.5 (same picks) %.1fx grid -> %s.' % (med['dpp0.5'] / med['grid'], 'MET' if k else 'not met',
                                                         med['dpplazy0.5'] / med['grid'], 'MET' if kl else 'not met'), '',
          'Toy reading: at 10 frames/s a frame has 100 ms; the picker share of that budget is median / 100 ms.',
          'Limits: laptop CPU, pure numpy, cached candidates (no detect/match/pose; end-to-end timing stays the Euler step of T65), '
          'MICRO-cache flights, not the 31 board flights. Tag [P].']
    txt = '\n'.join(L) + '\n'; print(txt)
    open(os.path.join(ROOT, a.out), 'w', encoding='utf-8').write(txt)


if __name__ == '__main__':
    main()

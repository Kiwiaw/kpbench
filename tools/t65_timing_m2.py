"""T65 step 2 (MAIN + SUB2, dispatch 2026-12-16 13:10): second-method picker-stage timing, same 480 cached frames as step 1.

  python tools/t65_timing_m2.py [--K 100] [--frames 480] [--reps 5] [--seed 0] [--out results/main/t65_timing_m2.md]

Method B differs from step 1 (tools/t65_cpu_timing.py, method A) in three ways: (1) estimator = 20 % trimmed mean of --reps
repeats per frame (step 1: fastest of 3); (2) picker order shuffled per frame and per repeat with numpy seed --seed (step 1:
fixed order); (3) timer = time.perf_counter_ns, read once per call. Frames come from the same frames() as step 1, so both
methods time the same inputs. Pick identity dpplazy0.5 vs dpp0.5 is re-checked as ordered arrays (step 1: as sets).
Reported: median over frames per picker and ratio to grid, next to step 1 (52.62x, 5.98x, 2.74x). Kill (dispatch 00:20):
any pick mismatch, or a ratio off by > 10 % relative to step 1 -> cost paragraph frozen. Tag [P] (laptop CPU, picker only;
end-to-end detect + match + pose needs images, which the laptop does not have). Toy: repeats 1, 2, 2, 3, 9 ms -> trimmed
mean drops 1 and 9 -> 2.33 ms.
"""
import argparse, os, sys, time
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench.pickers import parse                                              # noqa: E402
from t65_cpu_timing import frames, NAMES                                       # noqa: E402

STEP1 = {'dpp0.5': 52.62, 'dpplazy0.5': 5.98, 'cube0.5': 2.74}


def tmean(x, cut=0.2):
    """mean after dropping the lowest and highest cut share"""
    x = np.sort(x); k = int(len(x) * cut)
    return float(x[k:len(x) - k].mean())


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--K', type=int, default=100); ap.add_argument('--frames', type=int, default=480)
    ap.add_argument('--reps', type=int, default=5); ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--out', default=os.path.join('results', 'main', 't65_timing_m2.md'))
    a = ap.parse_args(argv); rng = np.random.default_rng(a.seed); F = frames(a.frames); pk = {p: parse(p) for p in NAMES}
    for p in NAMES:
        pk[p](*F[0][1:], a.K)                                                   # warm-up, not timed
    T = {p: np.empty(len(F)) for p in NAMES}; same = 0
    for i, (fl, u, v, s, z) in enumerate(F):
        R = {p: [] for p in NAMES}; picks = {}
        for _ in range(a.reps):
            for j in rng.permutation(len(NAMES)):
                p = NAMES[j]; t0 = time.perf_counter_ns(); idx = pk[p](u, v, s, z, a.K); R[p].append(time.perf_counter_ns() - t0)
                picks[p] = np.asarray(idx)
        for p in NAMES:
            T[p][i] = tmean(np.array(R[p], float)) / 1e6
        same += np.array_equal(picks['dpp0.5'], picks['dpplazy0.5'])
    med = {p: float(np.median(T[p])) for p in NAMES}
    L = ['# T65 step 2: second-method picker-stage timing, K%d, %d frames (same frames as step 1) [P]' % (a.K, len(F)), '',
         'tools/t65_timing_m2.py: 20 %% trimmed mean of %d repeats, picker order shuffled per repeat (seed %d), perf_counter_ns. '
         'Step 1 = tools/t65_cpu_timing.py (fastest of 3, fixed order), results/main/t65_cpu_timing.md.' % (a.reps, a.seed), '',
         '| picker | median ms (B) | median / grid (B) | step 1 ratio (A) | B / A - 1 |', '|---|---|---|---|---|']
    off = []
    for p in NAMES:
        r = med[p] / med['grid']; s1 = STEP1.get(p)
        if s1:
            off.append(abs(r / s1 - 1))
        L.append('| %s | %.3f | %.2fx | %s | %s |' % (p, med[p], r, '%.2fx' % s1 if s1 else '-', '%+.1f %%' % (100 * (r / s1 - 1)) if s1 else '-'))
    kill = same < len(F) or max(off) > 0.10
    L += ['', 'dpplazy0.5 returned the dpp0.5 picks in the same order on %d of %d frames.' % (same, len(F)), '',
          'Kill (any pick mismatch, or any ratio > 10 %% off step 1): largest ratio gap %.1f %% -> %s.' % (100 * max(off), 'MET' if kill else 'not met'),
          'Limits: laptop CPU, picker call only, MICRO-cache flights; end-to-end per-frame time still needs Euler (images). Tag [P].']
    txt = '\n'.join(L) + '\n'; print(txt)
    open(os.path.join(ROOT, a.out), 'w', encoding='utf-8').write(txt)


if __name__ == '__main__':
    main()

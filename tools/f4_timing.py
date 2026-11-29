"""F4 end-to-end timing wrapper (MAIN, dispatch 2026-11-29): stage timer, two estimators, synthetic self-test, cache dry run.

  python tools/f4_timing.py --selftest      # planted stage times must come back (no data needed)
  python tools/f4_timing.py --dry           # select stage only, MICRO cached candidates: proves the wrapper runs on real picks

Pre-registration: results/main/f4_end_to_end_timing_prereg.md. A frame's cost = detect + select + match + pose, each timed
with time.perf_counter_ns around the stage call (the caller synchronises the GPU inside the stage). One repeat = one pass over
all frames; repeat 0 is the warm-up and is dropped.
  estimator A  median over repeats of (stage time summed over frames / frames)        robust to a slow repeat
  estimator B  20 % trimmed mean of the per-frame stage times pooled over the repeats  robust to slow frames
Toy: stage times 10, 10, 10, 50 ms in one repeat of 4 frames -> A uses the mean 20 ms, B (trim 1 per side) uses 10 ms:
the two disagree by 2x, which is exactly the kind of gap the agreement rule must catch.
"""
import argparse, json, os, sys, time
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT)

STAGES = ('detect', 'select', 'match', 'pose')
TOL = 0.20          # the two estimators must agree within 20 % on every stage and on every end-to-end ratio
TRIM = 0.20


class StageTimer:
    """t = StageTimer(); with t('select'): ...; t.next_frame(); t.next_repeat(). Times in ms per (repeat, frame, stage)."""
    def __init__(self):
        self.rep = [[{}]]; self._s = None

    def __call__(self, stage):
        assert stage in STAGES and self._s is None, 'unknown or nested stage %s' % stage
        self._s = stage; return self

    def __enter__(self):
        self._t = time.perf_counter_ns()

    def __exit__(self, *exc):
        dt = (time.perf_counter_ns() - self._t) / 1e6; fr = self.rep[-1][-1]; fr[self._s] = fr.get(self._s, 0.0) + dt; self._s = None

    def next_frame(self):
        self.rep[-1].append({})

    def next_repeat(self):
        if not self.rep[-1][-1]:
            self.rep[-1].pop()
        self.rep.append([{}])

    def table(self):
        """-> array (repeats without warm-up, frames, stages) in ms; refuses ragged input"""
        R = [[f for f in r if f] for r in self.rep]; R = [r for r in R if r][1:]
        assert len(R) >= 3 and len(set(len(r) for r in R)) == 1, 'need >= 3 kept repeats with the same frames'
        return np.array([[[f.get(s, 0.0) for s in STAGES] for f in r] for r in R])


def est_a(T):
    return np.median(T.mean(1), 0)


def est_b(T):
    X = np.sort(T.reshape(-1, T.shape[2]), 0); k = int(TRIM * len(X))
    return X[k:len(X) - k].mean(0)


def summary(T):
    a, b = est_a(T), est_b(T)
    return dict(a=a, b=b, a_tot=float(a.sum()), b_tot=float(b.sum()), agree=bool(np.all(np.abs(a - b) <= TOL * np.maximum(np.minimum(a, b), 1e-9))))


def spin(ms):
    """busy wait: time.sleep is too coarse on Windows (about 15 ms steps) to plant a 2 ms stage"""
    t = time.perf_counter_ns() + int(ms * 1e6)
    while time.perf_counter_ns() < t:
        pass


def selftest(frames=25, repeats=4):
    """4 synthetic cost points with planted stage times (ms); warm-up repeat 5x slower; one planted slow frame per repeat at one point"""
    PLANT = {'p1': (4, 1, 6, 3), 'p2': (4, 1, 12, 4), 'p3': (4, 3, 6, 3), 'p4': (4, 20, 12, 4)}
    L = ['| point | planted ms (detect, select, match, pose) | A total | B total | planted total | worst stage error | estimators agree |', '|---|---|---|---|---|---|---|']; S = {}; ok = True
    for name, pl in PLANT.items():
        t = StageTimer()
        for r in range(repeats + 1):
            for f in range(frames):
                for s, ms in zip(STAGES, pl):
                    with t(s):
                        spin(ms * (5 if r == 0 else 1))
                t.next_frame()
            t.next_repeat()
        S[name] = summary(t.table()); s = S[name]
        rel = float(np.max(np.maximum(np.abs(s['a'] - pl), np.abs(s['b'] - pl)) / np.array(pl)))
        good = rel <= 0.05 and s['agree']; ok = ok and good
        L.append('| %s | %s | %.2f | %.2f | %d | %.1f %% | %s |' % (name, pl, s['a_tot'], s['b_tot'], sum(pl), 100 * rel, 'yes' if s['agree'] else 'NO'))
    ratio = lambda k, e: S[k][e] / S['p1'][e]
    for k in ('p2', 'p3', 'p4'):
        want = sum(PLANT[k]) / sum(PLANT['p1']); ra, rb = ratio(k, 'a_tot'), ratio(k, 'b_tot'); good = abs(ra / want - 1) <= 0.05 and abs(rb / want - 1) <= 0.05; ok = ok and good
        L.append(''); L.append('ratio %s / p1: planted %.3fx, A %.3fx, B %.3fx -> %s' % (k, want, ra, rb, 'recovered' if good else 'NOT recovered'))
    # the rule must also FAIL when it should: one frame in four 5x slower -> A and B differ by more than TOL
    t = StageTimer()
    for r in range(repeats + 1):
        for f in range(frames):
            with t('select'):
                spin(10 if f % 4 == 0 else 2)
            t.next_frame()
        t.next_repeat()
    s = summary(t.table()); caught = not s['agree']; ok = ok and caught
    L += ['', 'negative control (every 4th frame 5x slower in select): A %.2f ms, B %.2f ms -> disagreement %s' % (s['a'][1], s['b'][1], 'caught (rule works)' if caught else 'MISSED')]
    return ok, L


def dry(n_frames=60, repeats=3):
    """select stage only on cached MICRO candidates through the wrapper; reports agreement, keeps no end-to-end number"""
    from kpbench import pickers
    micro = json.load(open(os.path.join(ROOT, 'splits.json')))['micro']; fr = []
    for fid, qs in micro.items():
        c = np.load(os.path.join(ROOT, 'cache', '%s_raco.npz' % fid.replace('/', '_')))
        for f in qs:
            n = int(c['n'][f]); fr.append(tuple(c[k][f, :n].astype(float) for k in 'uvsz'))
    fr = fr[::max(1, len(fr) // n_frames)][:n_frames]
    L = ['| point | frames | kept repeats | select A ms | select B ms | estimators agree (20 %) |', '|---|---|---|---|---|---|']
    for name, K in (('cube0.5', 100), ('cube0.5', 400), ('dpplazy0.5', 100), ('dpplazy0.5', 400), ('dpp0.5', 100), ('dpp0.5', 400)):
        fn = pickers.parse(name); t = StageTimer()
        for r in range(repeats + 1):
            for u, v, s, z in fr:
                with t('select'):
                    fn(u, v, s, z, K)
                t.next_frame()
            t.next_repeat()
        T = t.table(); s = summary(T)
        L.append('| %s K%d | %d | %d | %.2f | %.2f | %s |' % (name, K, T.shape[1], T.shape[0], s['a'][1], s['b'][1], 'yes' if s['agree'] else 'NO'))
    return L


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--selftest', action='store_true'); ap.add_argument('--dry', action='store_true')
    ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'main', 'f4_timing_wrapper_selftest.md')); a = ap.parse_args()
    ok, T = selftest()
    L = ['# F4 timing wrapper: self-test and dry run (MAIN, 2026-11-29)', '',
         'Script: tools/f4_timing.py. Prereg: results/main/f4_end_to_end_timing_prereg.md. Nothing below is an end-to-end result.', '',
         '## Synthetic self-test (busy-wait stages, 25 frames, 4 kept repeats, warm-up repeat 5x slower and dropped)', ''] + T
    L += ['', 'Self-test: %s (rule: every stage within 5 %% of the planted time for both estimators, the 3 ratios within 5 %%, estimators agree, negative control caught).' % ('PASS' if ok else 'FAIL -> F4 stays [P], selection-only table')]
    if a.dry and ok:
        L += ['', '## Dry run: select stage only, MICRO cached candidates (laptop, wrapper execution proof)', '',
              'detect, match and pose cannot run on the laptop (no flight images or poses since the local_data cleanup), so only the select stage goes through the wrapper here. Selection-only times are already published (results/main/select_time_2026-11-22.md); these rows only show that the wrapper and the agreement rule execute on real picks.', ''] + dry()
    print('\n'.join(L[5:]))
    if a.selftest or a.dry:
        open(a.out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()

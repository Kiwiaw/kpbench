"""T73 R1 (SUB3): n_inl contrast of discordant vs concordant frames, as registered in results/sub3/discordant_probe_prereg.md,
mirror control and signal line as registered in results/sub1/cand13_ninl_prereg.md (commit ee8a4015, before this read).

  python tools/t73_r1.py      -> results/sub3/t73_r1_2026-12-08.md

delta = n_inl(dpp0.5) - n_inl(grid) per frame (no-pose n_inl -> 0). D = dpp0.5 success & grid fail, S = both succeed,
M = grid success & dpp0.5 fail. Per flight: median delta over D (or M) minus median delta over S; flights with < 3 frames in
D (M) excluded and counted. Flight bootstrap CI of the mean per-flight contrast (seed 0, 10 000 draws) + two-sided sign test.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.audit import labels, run_rows, flat_of
from kpbench.stats import fail_flags, sign_test
from kpbench.cache import REPO


def contrast(delta, A, S, FL, mn=3, seed=0, n_boot=10000):
    fl = sorted(set(FL)); c, drop = [], 0
    for f in fl:
        a, s = A & (FL == f), S & (FL == f)
        if a.sum() < mn or s.sum() == 0:
            drop += 1; continue
        c.append(np.median(delta[a]) - np.median(delta[s]))
    c = np.array(c); rng = np.random.default_rng(seed)
    bs = c[rng.integers(0, len(c), (n_boot, len(c)))].mean(1) if len(c) else np.zeros(1)
    b, w = int((c > 0).sum()), int((c < 0).sum())
    p2 = min(1.0, 2 * min(sign_test(b, w), sign_test(w, b)))
    return dict(kept=len(c), dropped=drop, mean=float(c.mean()) if len(c) else float('nan'), med=float(np.median(c)) if len(c) else float('nan'),
                lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), pos=b, neg=w, p2=p2)


def main():
    lab = labels()
    rd, rg = run_rows('raco_dpp0.5_K100_same_lg'), run_rows('raco_grid_K100_same_lg')
    assert [(r[0], r[1]) for r in rd] == [(r[0], r[1]) for r in rg] and len(rd) == 18571
    fl = flat_of(rd, lab); assert int(fl.sum()) == 1813
    fd, fg = fail_flags(rd).astype(bool), fail_flags(rg).astype(bool)
    assert int(fd[fl].sum()) == 192 and int(fg[fl].sum()) == 247
    FL = np.array([r[0] for r in rd])
    ni = lambda rows: np.array([r[6] if r[6] is not None else 0 for r in rows], float)
    delta = ni(rd) - ni(rg)
    D, S, M = fl & ~fd & fg, fl & ~fd & ~fg, fl & fd & ~fg
    r1, mi = contrast(delta, D, S, FL), contrast(delta, M, S, FL)
    sig = 'underpowered' if r1['kept'] < 10 else 'yes' if (r1['lo'] > 0 and mi['mean'] <= 0) else 'no'
    L = ['# T73 R1: n_inl contrast, discordant vs concordant frames (engineer 2026-12-08, dispatch 13:09 SUB3)', '',
         'Registered in results/sub3/discordant_probe_prereg.md (6 Dec); mirror control + signal line in results/sub1/cand13_ninl_prereg.md',
         '(commit ee8a4015, before this read). tools/t73_r1.py, committed K100 board rows, 1813 flat frames, 31 flights.', '',
         'Guards: 18571 rows, same keys, 1813 flat, flat fails dpp0.5 192 / grid 247 = board: PASS.', '',
         'Sets (flat): D = %d (dpp0.5 ok, grid fail), M = %d (grid ok, dpp0.5 fail), S = %d (both ok), both fail %d.' % (D.sum(), M.sum(), S.sum(), (fl & fd & fg).sum()),
         'Frame medians of delta = n_inl(dpp0.5) - n_inl(grid): D %+.1f, M %+.1f, S %+.1f.' % (np.median(delta[D]), np.median(delta[M]), np.median(delta[S])), '',
         '| read | flights kept / dropped (< 3 frames) | mean per-flight contrast | 95 % flight CI | median | flights + / - | sign p2 |', '|---|---|---|---|---|---|---|']
    for name, r in (('R1 (D - S)', r1), ('mirror (M - S)', mi)):
        L.append('| %s | %d / %d | %+.2f | [%+.2f, %+.2f] | %+.2f | %d / %d | %.4g |' % (name, r['kept'], r['dropped'], r['mean'], r['lo'], r['hi'], r['med'], r['pos'], r['neg'], r['p2']))
    L += ['', 'Kill (6 Dec prereg): R1 CI includes 0 -> "inlier count does not separate discordant frames": %s.' % ('MET' if r1['lo'] <= 0 <= r1['hi'] else 'not met'),
          '', 'R1 signal: %s' % sig, '',
          'Descriptive only, no mechanism claim (prereg). n_inl is the count of the pose the picker produced, so a gap on D partly restates',
          'that dpp0.5 posed there; the mirror read is the control for exactly that.']
    out = os.path.join(REPO, 'results', 'sub3', 't73_r1_2026-12-08.md'); open(out, 'w', encoding='utf8').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()

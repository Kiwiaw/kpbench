"""T93 step 2: board CIs regenerated with true flight blocks (fixed leaderboard.py) vs the committed 13 Oct board,
second method = kpbench.audit.run_rows (flight from the file name) + boot_ci, and paired flat diffs vs dpp0.5.
  python results/audit/t93_step2.py <old_leaderboard.json>
"""
import sys, json, numpy as np
sys.path.insert(0, '.')
from kpbench.audit import run_rows, labels, flat_of
from kpbench.stats import fail_flags, block_ids, boot_ci, paired_diff
old = {e['picker']: e for e in json.load(open(sys.argv[1]))['runs']}
new = {e['picker']: e for e in json.load(open('results/leaderboard.json'))['runs']}
lab = labels(); P = ['dpp0.5', 'cube0.5', 'grid', 'sd']; D = {}; gap = 0
print('| picker | bin | n | old (13 Oct, col-0 blocks) | new leaderboard.json | 2nd method (audit.run_rows) | max gap new-2nd |')
print('|---|---|---|---|---|---|---|')
for p in P:
    rows = run_rows('raco_%s_K100_same_lg' % p); F = fail_flags(rows); fl = [r[0] for r in rows]; q = [r[1] for r in rows]
    b = block_ids(fl, q); m85, m95 = flat_of(rows, lab), flat_of(rows, lab, 0.95); D[p] = (F, b, m85, q, fl)
    for k, m in (('all', np.ones(len(F), bool)), ('flat', m85), ('vflat', m95)):
        s = boot_ci(F[m], b[m]); o, n = old[p][k], new[p][k]; g = max(abs(n[1] - s[1]), abs(n[2] - s[2])); gap = max(gap, g)
        assert new[p]['n_' + k] == int(m.sum()), (p, k)
        print('| %s | %s | %d | %.2f [%.2f, %.2f] | %.2f [%.2f, %.2f] | %.2f [%.2f, %.2f] | %.3f |' % (p, k, m.sum(), *o, *n, *s, g))
print('\nmax |new - 2nd method| over 12 cells: %.4f pt' % gap)
F0, b0, m0, q0, fl0 = D['dpp0.5']
for p in P[1:]:
    F1, b1, m1, q1, fl1 = D[p]; assert q1 == q0 and fl1 == fl0
    for nb in (1000, 10000):
        d = paired_diff(F1[m0], F0[m0], b0[m0], n_boot=nb)
        print('paired flat %s - dpp0.5 (%d boots): %+.2f [%+.2f, %+.2f]  fails %d vs %d of %d' % (p, nb, *d, F1[m0].sum(), F0[m0].sum(), m0.sum()))

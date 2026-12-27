"""T99 step 3 counts (results/main/kill_lines_2026-12-27.md), from the saved MICRO rows. Counts only.
    python tools/t99_past8_counts.py    -> results/main/past8_counts_2026-12-27.json
(1) per map setting: flat frames failed by grid, sd and dpp0.5 together (three rules; past8 has no cube0.5 row);
(2) ret10 / past4: the frames failed by all four rules split into 'no pose' and 'pose, but > 25 cm or > 2 deg' (per rule).
Toy: frame failed by all four, dpp0.5 found no pose, grid found one 3 m off -> dpp0.5 'no pose', grid 'pose, wrong'."""
import os, sys, json, gzip
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.cache import REPO
from kpbench.stats import fail_flags


def rows(name, mode):
    J = json.load(gzip.open(os.path.join(REPO, 'results', 'eval', 'micro', 'raco_%s_K100_lg_%s.json.gz' % (name, mode)), 'rt'))
    f = fail_flags(J['rows'])
    return {(r[0], r[1]): (bool(x), r[2] is None) for r, x, fl in zip(J['rows'], f, J['flat']) if fl}


if __name__ == '__main__':
    out = {}
    for m in ('ret10', 'past4', 'past8'):
        rules = ['grid', 'sd', 'dpp0.5'] + ([] if m == 'past8' else ['cube0.5']); S = {r: rows(r, m) for r in rules}
        three = [k for k in S['grid'] if all(S[r][k][0] for r in ('grid', 'sd', 'dpp0.5'))]
        o = dict(fails={r: sum(x[0] for x in S[r].values()) for r in rules}, all_three_fail=len(three))
        if m != 'past8':
            al = [k for k in three if S['cube0.5'][k][0]]; o['all_four_fail'] = len(al)
            o['no_pose_among_all_four'] = {r: sum(S[r][k][1] for k in al) for r in rules}
            o['pose_but_wrong_among_all_four'] = {r: sum(not S[r][k][1] for k in al) for r in rules}
            o['no_pose_under_every_rule'] = sum(all(S[r][k][1] for r in rules) for k in al)
            o['pose_under_every_rule'] = sum(not any(S[r][k][1] for r in rules) for k in al)
        out[m] = o
    d8, d4 = rows('dpp0.5', 'past8'), rows('dpp0.5', 'past4')
    out['dpp0.5_past8_vs_past4'] = dict(rescued=sum(d4[k][0] and not d8[k][0] for k in d4), new_fails=sum(d8[k][0] and not d4[k][0] for k in d4))
    json.dump(out, open(os.path.join(REPO, 'results', 'main', 'past8_counts_2026-12-27.json'), 'w'), indent=1); print(json.dumps(out))

"""T99 step 2 (b): which flat frames fail under every rule, per map setting (results/main/kill_lines_2026-12-26.md). Counts only.
    python tools/t99_allfail.py     (reads results/eval/micro rows of grid, sd, dpp0.5, cube0.5; old map has no sd row -> three rules there)
Toy: frame failed by grid, sd, dpp0.5 and cube0.5 -> 'all'; failed by dpp0.5 alone -> 'dpp0.5 only'."""
import os, sys, json, gzip
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.cache import REPO
from kpbench.stats import fail_flags

RULES = ['grid', 'sd', 'dpp0.5', 'cube0.5']


def fails(name, mode):
    fn = os.path.join(REPO, 'results', 'eval', 'micro', 'raco_%s_K100_lg%s.json.gz' % (name, '' if mode == 'same' else '_' + mode))
    if not os.path.exists(fn):
        return None
    J = json.load(gzip.open(fn, 'rt')); f = fail_flags(J['rows'])
    return {(r[0], r[1]) for r, x, fl in zip(J['rows'], f, J['flat']) if x and fl}


if __name__ == '__main__':
    out = {}; S = {}
    for m in ('same', 'ret10', 'past4'):
        S[m] = {r: fails(r, m) for r in RULES}; have = [r for r in RULES if S[m][r] is not None]
        al = set.intersection(*[S[m][r] for r in have]); an = set.union(*[S[m][r] for r in have])
        o = dict(rules=have, fails={r: len(S[m][r]) for r in have}, all_fail=len(al), any_fail=len(an))
        for r in have:
            o[r + '_only'] = len(S[m][r] - set.union(*[S[m][x] for x in have if x != r]))
        if 'grid' in have and 'dpp0.5' in have:
            o['dpp0.5_fail_grid_ok'] = len(S[m]['dpp0.5'] - S[m]['grid']); o['grid_fail_dpp0.5_ok'] = len(S[m]['grid'] - S[m]['dpp0.5'])
        o['per_flight_all_fail'] = {f: sum(1 for x in al if x[0] == f) for f in sorted({x[0] for x in an})}
        out[m] = o
    d, g = S['past4']['dpp0.5'], S['past4']['grid']; extra = d - S['ret10']['dpp0.5']
    out['past4_vs_ret10_dpp0.5'] = dict(net_extra=len(d) - len(S['ret10']['dpp0.5']), new_fails=len(extra), rescued=len(S['ret10']['dpp0.5'] - d),
                                        new_fails_grid_also_fails=len(extra & g))
    json.dump(out, open(os.path.join(REPO, 'results', 'main', 'map_settings_allfail_2026-12-26.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))

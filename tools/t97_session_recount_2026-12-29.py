"""T97 session recount, 29 Dec 2026: every count of tools/eng_2026-12-29.py again from the saved row files, json + gzip only
(no kpbench import, own fail rule, own grouping). Tolerance 0 frames.   python tools/t97_session_recount_2026-12-29.py
Toy: stored 'grid pool 300: 131 fails' -> this script reads the row file, counts rows with no pose or > 25 cm or > 2 deg, must get 131."""
import os, json, gzip
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'results'); EV = os.path.join(R, 'eval', 'micro')
checks = []


def rows(name):
    return json.load(gzip.open(os.path.join(EV, 'raco_%s.json.gz' % name), 'rt'))


def bad(r, cm=25.0, deg=2.0):
    return r[2] is None or r[2] > cm or r[3] > deg


def failset(name, cm=25.0, deg=2.0):
    return {(r[0], r[1]) for r in rows(name)['rows'] if bad(r, cm, deg)}


def check(what, mine, stored):
    checks.append((what, mine, stored, mine == stored)); print('%-58s %-22s %-22s %s' % (what, mine, stored, 'ok' if mine == stored else 'MISS'))


def get(lane, name):
    fn = os.path.join(R, lane, name + '_2026-12-29.json')
    return json.load(open(fn)) if os.path.exists(fn) else None


def groups(m):
    four = ['grid', 'sd', 'dpp0.5', 'cube0.5']; J = {p: rows('%s_K100_lg_%s' % (p, m))['rows'] for p in four}
    al = None
    for p in four:
        s = {(r[0], r[1]) for r in J[p] if bad(r)}; al = s if al is None else al & s
    npose = {k: 0 for k in al}
    for p in four:
        for r in J[p]:
            if (r[0], r[1]) in npose and r[2] is not None: npose[(r[0], r[1])] += 1
    return {'pose_every_rule': {k for k, n in npose.items() if n == 4}, 'no_pose_every_rule': {k for k, n in npose.items() if n == 0},
            'mixed': {k for k, n in npose.items() if 0 < n < 4}}


for m in ('ret10', 'past4'):
    S = get('audit', 't97_unlimitedK_micro_%s' % m)
    if S:
        g = groups(m); J = rows('all_K2000_lg_%s_allfail' % m); ok = {(r[0], r[1]) for r in J['rows'] if not bad(r)}
        true = {(r[0], r[1]): J['onplane'][r[0]][str(r[1])][4] for r in J['rows']}
        check('unlimited K %s rows' % m, len(J['rows']), S['frames'])
        for n, s in g.items():
            check('unlimited K %s %s: n / pass / >= 12 true' % (m, n), [len(s), len(s & ok), sum(true[k] >= 12 for k in s)], [S[n]['n'], S[n]['passed'], S[n]['solvable']])
        check('unlimited K %s total pass' % m, len(ok), S['passed'])
    S = get('main', 't75_pool_vs_rule_micro_%s' % m)
    if S:
        for a, v in S['arms'].items():
            check('pool %s %s flat fails' % (m, a), len(failset('%s_K100_lg_%s' % (a, m))), v['flat_fails'])
        for P, s in (('300', 'ssc1p300'), ('500', 'ssc1p500'), ('2000', 'ssc')):
            a = failset('pool%s+grid_K100_lg_%s' % (P, m)); b = failset('%s_K100_lg_%s' % (s, m)); v = S['grid_vs_ssc'][P]
            check('pool %s grid vs ssc P %s' % (m, P), [len(a), len(b), len(a - b), len(b - a)], [v['grid'], v['ssc'], v['only_grid'], v['only_ssc']])
S = get('main', 'e1_reseed_micro')
if S:
    moved = set()
    for k in range(4):
        for p in ('grid', 'sd', 'dpp0.5', 'cube0.5'):
            ok = {(r[0], r[1]) for r in rows('%s_K100_lg_ret10_allfail_s%d' % (p, k))['rows'] if not bad(r)}
            check('re-seed %s seed %d passes' % (p, k), len(ok), S['per']['%s s%d' % (p, k)]); moved |= ok if k else set()
    check('re-seed frames moved', len(moved), S['moved'])
S = get('main', 'e2_threshold_sweep_micro')
if S:
    T = [(2, 5), (1, 10), (2, 10), (1, 25), (2, 25), (2, 50), (5, 25), (5, 50), (10, 500)]
    for m in ('ret10', 'past4'):
        for p in ('dpp0.5', 'cube0.5', 'grid', 'ssc', 'sd'):
            rr = rows('%s_K100_lg_%s' % (p, m))['rows']
            check('sweep %s %s (9 thresholds)' % (m, p), [sum(bad(r, c, d) for r in rr) for d, c in T], S[m][p])
S = get('sub3', 'onplane_micro')
if S:
    for m in ('ret10', 'past4'):
        a = rows('dpp0.5_K100_lg_%s_p' % m); b = rows('cube0.5_K100_lg_%s_p' % m)
        d = [a['onplane'][r[0]][str(r[1])][0] - b['onplane'][r[0]][str(r[1])][0] for r in a['rows']]
        check('on-plane %s mean d / dpp higher / cube higher' % m, [round(sum(d) / len(d), 4), sum(x > 0 for x in d), sum(x < 0 for x in d)],
              [S[m]['d_dpp_minus_cube'], S[m]['dpp_higher'], S[m]['cube_higher']])
n = sum(c[3] for c in checks); print('\nPASS %d of %d' % (n, len(checks)))
json.dump(dict(passed=n, total=len(checks), misses=[c[:3] for c in checks if not c[3]]), open(os.path.join(R, 'audit', 'session_recount_2026-12-29.json'), 'w'), indent=1)

"""Independent recount of the 30 Dec counts (json + gzip only, no kpbench import, own fail rule and own loops).
    python tools/recount_2026-12-30.py      -> prints 'k of n counts agree'; exit 1 on any mismatch
Reads the per-frame probe files, the stored MICRO rows, the board rows and the labels; compares with the session JSONs."""
import os, sys, json, gzip
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EV = os.path.join(R, 'results', 'eval', 'micro'); DAY = '2026-12-30'
bad = []; n = 0


def chk(name, a, b):
    global n
    n += 1
    if a != b: bad.append('%s: recount %s, session %s' % (name, a, b))


def gz(p): return json.load(gzip.open(p, 'rt'))
def failed(r, cm=25, deg=2): return r[2] is None or r[2] > cm or r[3] > deg
def med(x): x = sorted(x); return x[len(x) // 2] if len(x) % 2 else (x[len(x) // 2 - 1] + x[len(x) // 2]) / 2


# MAIN probe
for m in ('ret10', 'past4'):
    P = gz(os.path.join(EV, 'outlier_probe_%s.json.gz' % m))['frames']; S = json.load(open(os.path.join(R, 'results', 'main', 'outlier_ratio_micro_%s_%s.json' % (m, DAY))))
    chk(m + ' frames', len(P), S['frames']); chk(m + ' base', sum(1 for e in P.values() if e['base']), S['base_passed'])
    for t in (6, 12, 20): chk('%s >= %d true' % (m, t), sum(1 for e in P.values() if e['gt_by_conf'].count('1') >= t), S['c_counts']['>=%d' % t])
    chk(m + ' oracle n', sum(1 for e in P.values() if e['true'] >= 12), S['a_oracle']['n'])
    chk(m + ' oracle pass', sum(1 for e in P.values() if e['true'] >= 12 and e['oracle']), S['a_oracle']['passed'])
    for N in ('50', '100', '200'):
        c = [sum(1 for e in P.values() if e['top'][N][k]) for k in range(4)]
        chk('%s top %s seed 0' % (m, N), c[0], S['b_top'][N]['seed0']); chk('%s top %s seeds 1-3' % (m, N), c[1:], S['b_top'][N]['seeds123']); chk('%s top %s cell' % (m, N), sorted(c[1:])[1], S['b_top'][N]['cell'])
        chk('%s top %s frames with 12 true kept' % (m, N), sum(1 for e in P.values() if e['gt_by_conf'][:int(N)].count('1') >= 12), S['b_top'][N]['frames_12_true_kept'])

# SUB2 flat-definition sweep and thresholds
RULES = ['grid', 'sd', 'dpp0.5', 'cube0.5']; S = json.load(open(os.path.join(R, 'results', 'main', 'e2_flatdef_micro_%s.json' % DAY)))
pf = {f: {int(q): v.get('plane_frac') for q, v in json.load(open(os.path.join(R, 'results', 'labels', f.replace('/', '_') + '.json'))).items()} for f in ('oldtown/P001', 'hospital/P041')}


def cellcheck(name, rows, keep, s, cm=25, deg=2):
    al = None
    for p in RULES:
        f = {(r[0], r[1]) for r in rows[p] if keep(r) and failed(r, cm, deg)}; chk('%s %s' % (name, p), len(f), s[p]); al = f if al is None else al & f
    chk(name + ' all-rule', len(al), s['all_rule']); chk(name + ' n', sum(1 for r in rows['grid'] if keep(r)), s['n'])


for m in ('ret10', 'past4'):
    rows = {p: gz(os.path.join(EV, 'raco_%s_K100_lg_%s.json.gz' % (p, m)))['rows'] for p in RULES}
    for t, s in S['strict'][m].items(): cellcheck('%s flat >= %s' % (m, t), rows, lambda r, t=float(t): pf[r[0]][r[1]] >= t, s)
    for k, s in S['thresholds'][m].items():
        d, c = k.replace(' deg', '').replace(' cm', '').split(' / '); cellcheck('%s %s' % (m, k), rows, lambda r: True, s, float(c), float(d))
rows = {p: [[f] + r[1:] for f in pf for r in gz(os.path.join(R, 'results', 'runs', 'raco_%s_K100_same_lg' % p, f.replace('/', '_') + '.json.gz'))['rows']] for p in RULES}
for t, s in S['loose_old_map'].items(): cellcheck('old map flat >= %s' % t, rows, lambda r, t=float(t): pf[r[0]].get(r[1]) is not None and pf[r[0]][r[1]] >= t, s)

# SUB2 objection 23
S = json.load(open(os.path.join(R, 'results', 'audit', 'obj23_flight_equal_%s.json' % DAY))); d = os.path.join(R, 'results', 'runs'); diffs = []; tot = [0, 0, 0]
for fn in sorted(os.listdir(os.path.join(d, 'raco_grid_K100_same_lg'))):
    if not fn.endswith('.json.gz'): continue
    L = {int(q): v.get('plane_frac') for q, v in json.load(open(os.path.join(R, 'results', 'labels', fn[:-8] + '.json'))).items()}; c = []
    for p in ('dpp0.5', 'grid'):
        rr = [r for r in gz(os.path.join(d, 'raco_%s_K100_same_lg' % p, fn))['rows'] if L.get(r[1]) is not None and L[r[1]] >= 0.85]; c.append((sum(1 for r in rr if failed(r)), len(rr)))
    tot[0] += c[0][0]; tot[1] += c[1][0]; tot[2] += c[1][1]
    if c[1][1]: diffs.append(100.0 * (c[1][0] - c[0][0]) / c[1][1])
chk('board dpp0.5', tot[0], S['counts']['dpp']); chk('board grid', tot[1], S['counts']['grid']); chk('board flat frames', tot[2], S['counts']['n'])
chk('flights with flat', len(diffs), S['flights_with_flat']); chk('flight-equal mean', round(sum(diffs) / len(diffs), 3), S['flight_equal_mean_pt'])
chk('better', sum(1 for x in diffs if x > 0), S['better']); chk('worse', sum(1 for x in diffs if x < 0), S['worse']); chk('tied', sum(1 for x in diffs if x == 0), S['tied'])

# SUB3 true-match share (only if that step ran)
p3 = os.path.join(R, 'results', 'sub3', 'true_share_micro_%s.json' % DAY)
if os.path.exists(p3):
    S = json.load(open(p3))
    for m in ('ret10', 'past4'):
        for p in RULES:
            J = gz(os.path.join(EV, 'raco_%s_K100_lg_%s_pg.json.gz' % (p, m))); t = [len(J['onplane'][r[0]][str(r[1])][6]) for r in J['rows']]
            chk('%s %s fails' % (m, p), sum(1 for r in J['rows'] if failed(r)), S[m]['rules'][p]['fails']); chk('%s %s median true' % (m, p), float(med(t)), S[m]['rules'][p]['median_true'])
            chk('%s %s frames under 12 true' % (m, p), sum(1 for x in t if x < 12), S[m]['rules'][p]['frames_under_12_true'])
            chk('%s %s fails under 12 true' % (m, p), sum(1 for r, x in zip(J['rows'], t) if x < 12 and failed(r)), S[m]['rules'][p]['fails_under_12_true'])
print('%d of %d counts agree' % (n - len(bad), n)); print('\n'.join(bad)); sys.exit(1 if bad else 0)

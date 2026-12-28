"""T97: independent recount of the 28 Dec session counts (json + gzip only; no kpbench import, own fail rule).
    python tools/t97_session_recount_2026-12-28.py   -> results/audit/session_2026-12-28.json, prints PASS / FAIL per count
fail = no pose, or position error > 25 cm, or rotation error > 2 deg. Tolerance 0 frames; rep5 to 4 decimals.
Compared against the session's own outputs: results/main/solvable_2026-12-28.json, results/sub1/cand15_read_2026-12-28.json,
results/sub3/score_power_micro_2026-12-28.json."""
import os, json, gzip
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')


def rows(name):
    return json.load(gzip.open(os.path.join(R, 'eval', 'micro', name + '.json.gz'), 'rt'))


def bad(r):
    return r[2] is None or r[2] > 25 or r[3] > 2


def failset(J):
    return {(r[0], r[1]) for r in J['rows'] if bad(r)}


if __name__ == '__main__':
    chk = []
    def add(what, got, want):
        chk.append(dict(what=what, got=got, want=want, ok=got == want))
    # MAIN, T99 step 4
    S = json.load(open(os.path.join(R, 'main', 'solvable_2026-12-28.json')))
    for m in ('ret10', 'past4'):
        F = {p: rows('raco_%s_K100_lg_%s' % (p, m)) for p in ('grid', 'sd', 'dpp0.5', 'cube0.5')}
        al = set.intersection(*[failset(J) for J in F.values()]); posed = {p: {(r[0], r[1]) for r in J['rows'] if r[2] is not None} for p, J in F.items()}
        grp = {'pose_every_rule': {k for k in al if all(k in posed[p] for p in F)}, 'no_pose_every_rule': {k for k in al if not any(k in posed[p] for p in F)}}
        grp['mixed'] = al - grp['pose_every_rule'] - grp['no_pose_every_rule']
        for p in ('dpp0.5', 'grid'):
            J = rows('raco_%s_K100_lg_%s_pg' % (p, m)); n = {(r[0], r[1]): len(J['onplane'][r[0]][str(r[1])][6]) for r in J['rows']}
            add('%s %s flat fails' % (p, m), len(failset(J)), S[m][p]['flat_fails'])
            add('%s %s own fails solvable' % (p, m), sum(n[k] >= 12 for k in failset(J)), S[m][p]['own_fails']['solvable'])
            for g, K in grp.items():
                add('%s %s %s n' % (p, m, g), len(K), S[m][p][g]['n']); add('%s %s %s solvable' % (p, m, g), sum(n[k] >= 12 for k in K), S[m][p][g]['solvable'])
                add('%s %s %s zero' % (p, m, g), sum(n[k] == 0 for k in K), S[m][p][g]['zero'])
    # SUB1, T95: fail counts and rule-3 discordant frames
    C = json.load(open(os.path.join(R, 'sub1', 'cand15_read_2026-12-28.json')))
    for m in ('ret10', 'past4'):
        F = {p: failset(rows('raco_%s_K100_lg_%s_p' % (p, m))) for p in ('grid', 'sd', 'dpp0.5', 'cube0.5')}
        for p in F:
            add('cand15 %s %s fails' % (p, m), len(F[p]), C[m]['per_rule'][p]['fails'])
        for u in ('grid', 'dpp0.5'):
            add('cand15 %s|sd %s discordant' % (u, m), len(F[u] ^ F['sd']), C[m]['contrast'][u + '|sd']['rule3']['n'])
    # SUB3, T100 step 3
    P = json.load(open(os.path.join(R, 'sub3', 'score_power_micro_2026-12-28.json')))
    for a in ('dppsp0.5g1.836', 'dppsp0.5g0.918', 'dppsp0.5c'):
        for m in ('ret10', 'past4'):
            J = rows('raco_%s_K100_lg_%s_p' % (a, m)); rep = [r[8] for r in J['rows'] if r[8] is not None]
            add('%s %s flat fails' % (a, m), len(failset(J)), P['arms'][a][m]['flat_fails'])
            add('%s %s rep5' % (a, m), round(sum(rep) / len(rep), 4), P['arms'][a][m]['rep5'])
    out = dict(n=len(chk), passed=sum(c['ok'] for c in chk), checks=chk)
    os.makedirs(os.path.join(R, 'audit'), exist_ok=True); json.dump(out, open(os.path.join(R, 'audit', 'session_2026-12-28.json'), 'w'), indent=1)
    for c in chk:
        if not c['ok']: print('FAIL', c)
    print('%s %d of %d' % ('PASS' if out['passed'] == out['n'] else 'FAIL', out['passed'], out['n']))

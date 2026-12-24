"""Tier-1 robustness: score ranking (sd) minus grid, flat-frame fails on the 31 board flights (raco, K100, same map, LightGlue).
Rule and kill line: results/audit/tier1_rule_2026-12-23.md. Second method: json + gzip + numpy + math, no kpbench import.
usage: python tools/tier1_grid_vs_score.py   -> prints all numbers as json (writes nothing)"""
import glob, gzip, json, math, os, sys
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
P = ['sd', 'grid', 'dpp0.5']; EXPECT = {'sd': 295, 'grid': 247, 'dpp0.5': 192}; N_FLAT = 1813
OUT4 = ['hospital/P041', 'oldtown/P001', 'oldtown/P007', 'hospital/P043']      # same 4 flights as tools/maxinl_switcher.py
NB = 10000


def load(p):
    """{(flight, query): fail}; fail = no pose, > 25 cm or > 2 deg. The flight is the file's 'flight' field (row column 0 is always 0)"""
    d = os.path.join(R, 'runs', 'raco_%s_K100_same_lg' % p); c = json.load(open(os.path.join(d, 'meta.json')))['cols']
    iq, ie, ir = c.index('q'), c.index('err_cm'), c.index('rot_deg'); out = {}
    for fn in sorted(glob.glob(os.path.join(d, '*.json.gz'))):
        J = json.load(gzip.open(fn, 'rt')); assert J['flight'].replace('/', '_') == os.path.basename(fn)[:-8], fn
        for r in J['rows']:
            k = (J['flight'], r[iq]); assert k not in out, k
            out[k] = r[ie] is None or r[ie] > 25 or r[ir] is None or r[ir] > 2
    return out


def boot(d, unit):
    """pooled difference in points and its 95 % percentile interval, resampling the values of unit with replacement"""
    _, inv = np.unique(unit, return_inverse=True); m = inv.max() + 1
    s, n = np.bincount(inv, d, m), np.bincount(inv, None, m)
    pick = np.random.default_rng(0).integers(0, m, (NB, m)); b = 100 * s[pick].sum(1) / n[pick].sum(1)
    return dict(diff=round(100 * d.sum() / len(d), 3), ci95=[round(float(x), 3) for x in np.percentile(b, [2.5, 97.5])], units=int(m))


def contrast(F, a, b, fl, q, m):
    """a minus b on the frames of mask m: counts, whole-flight interval (the rule), 20-frame-block interval (the unit tier 2 was quoted with)"""
    d = (F[a] - F[b])[m]
    return dict(n=int(m.sum()), a=int(F[a][m].sum()), b=int(F[b][m].sum()), whole_flight=boot(d, fl[m]),
                block20=boot(d, np.array(['%s:%d' % (f, x // 20) for f, x in zip(fl[m], q[m])])))


def main():
    X = {p: load(p) for p in P}; keys = sorted(X['sd']); assert all(set(X[p]) == set(keys) for p in P), 'queries differ'
    lab = {f: json.load(open(os.path.join(R, 'labels', f.replace('/', '_') + '.json'))) for f in sorted({k[0] for k in keys})}
    flat = [k for k in keys if (lab[k[0]][str(k[1])]['plane_frac'] or 0) >= 0.85]
    fl = np.array([k[0] for k in flat]); q = np.array([k[1] for k in flat]); F = {p: np.array([X[p][k] for k in flat], int) for p in P}
    got = {p: int(F[p].sum()) for p in P}
    if got != EXPECT or len(flat) != N_FLAT or len(lab) != 31: sys.exit('SELF-CHECK FAILED: %s of %d, %d flights' % (got, len(flat), len(lab)))
    keep = ~np.isin(fl, OUT4); every = np.ones(len(fl), bool); s, g = F['sd'], F['grid']
    out = dict(flat_fails=got, n_flat=len(flat), n_all=len(keys), flights=len(lab), flights_with_flat=len(set(fl)),
               discordant=dict(sd_only=int((s & (1 - g)).sum()), grid_only=int((g & (1 - s)).sum()), both=int((s & g).sum())))
    out['sd_minus_grid'] = dict(board=contrast(F, 'sd', 'grid', fl, q, every), leave4=contrast(F, 'sd', 'grid', fl, q, keep))
    out['grid_minus_dpp'] = dict(board=contrast(F, 'grid', 'dpp0.5', fl, q, every), leave4=contrast(F, 'grid', 'dpp0.5', fl, q, keep))
    U = sorted(set(fl)); full = 100 * (s - g).mean()
    lofo = {f: float(100 * (s - g)[fl != f].mean()) for f in U}; lo, hi = min(lofo, key=lofo.get), max(lofo, key=lofo.get)
    mv = max(U, key=lambda f: abs(lofo[f] - full))
    out['leave_one_out'] = dict(min=[lo, round(lofo[lo], 3)], max=[hi, round(lofo[hi], 3)], moves_most=[mv, round(lofo[mv] - full, 3)],
                                sign_flips=[f for f in U if lofo[f] <= 0])
    per = {f: [int((fl == f).sum()), int(s[fl == f].sum()), int(g[fl == f].sum())] for f in U}
    for name, S in (('board', U), ('leave4', [f for f in U if f not in OUT4])):
        w = sum(per[f][2] < per[f][1] for f in S); l = sum(per[f][2] > per[f][1] for f in S); n = w + l
        tail = lambda k: sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n
        out['sign_' + name] = dict(grid_better=w, grid_worse=l, tied=len(S) - n, p_one=round(tail(w), 6), p_two=round(min(1, 2 * tail(max(w, l))), 6))
    out['per_flight_n_sd_grid'] = per
    names = sorted(os.path.relpath(d, R).replace(os.sep, '/') for p in ('sd', 'grid') for d in glob.glob(os.path.join(R, 'runs*', 'raco_%s_K100_*' % p)))
    out['other_maps'] = dict(ret10=[d for d in names if 'ret10' in d], past4=[d for d in names if 'past' in d or 'kf4' in d],
                             other_in_runs=[d for d in names if d.startswith('runs/') and '_same_' not in d])
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()

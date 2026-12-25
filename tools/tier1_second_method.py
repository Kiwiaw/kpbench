"""T97: second-method recount of results/audit/tier1_grid_vs_score_2026-12-23.md (rule: tier1_second_method_rule_2026-12-25.md).

Independent of tools/tier1_grid_vs_score.py and kpbench.stats: json + gzip + numpy only, multinomial-weight bootstrap.
    python tools/tier1_second_method.py     -> results/audit/tier1_second_method_2026-12-24.md + tier1_per_flight_2026-12-25.csv
"""
import os, json, gzip, glob, math
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = {p: os.path.join(REPO, 'results', 'runs', 'raco_%s_K100_same_lg' % p) for p in ('sd', 'grid', 'dpp0.5')}
OUT4 = ('hospital/P041', 'hospital/P043', 'oldtown/P001', 'oldtown/P007')
DRAWS, SEED, TOL = 20000, 20261225, 0.10
NOTE = {  # (contrast, unit, 4 flights out) -> interval printed in the checked note
    ('sd-grid', 'flight', False): (1.14, 3.89), ('sd-grid', 'flight', True): (-0.16, 3.40), ('sd-grid', 'block', True): (0.09, 3.41),
    ('grid-dpp0.5', 'block', False): (1.43, 4.78), ('grid-dpp0.5', 'flight', True): (0.14, 4.06)}


def load():
    """-> list of (flight, q, fail_sd, fail_grid, fail_dpp) for the flat frames, joined on (flight, q)"""
    tab = {}
    for p, d in RUNS.items():
        for f in sorted(glob.glob(os.path.join(d, '*.json.gz'))):
            j = json.load(gzip.open(f, 'rt')); fl = j['flight']
            for r in j['rows']:
                bad = r[2] is None or r[2] > 25 or r[3] > 2
                tab.setdefault((fl, int(r[1])), {})[p] = int(bad)
    lab = {}
    out = []
    for (fl, q), v in sorted(tab.items()):
        if len(v) != 3:
            raise SystemExit('unpaired row %s %d' % (fl, q))
        if fl not in lab:
            lab[fl] = json.load(open(os.path.join(REPO, 'results', 'labels', fl.replace('/', '_') + '.json')))
        if lab[fl][str(q)]['plane_frac'] >= 0.85:
            out.append((fl, q, v['sd'], v['grid'], v['dpp0.5']))
    return out, len(tab)


def groups(rows, unit):
    """per resampling unit: [n, sd, grid, dpp] sums"""
    g = {}
    for fl, q, a, b, c in rows:
        k = fl if unit == 'flight' else (fl, q // 20)
        s = g.setdefault(k, [0, 0, 0, 0]); s[0] += 1; s[1] += a; s[2] += b; s[3] += c
    return np.array([g[k] for k in sorted(g, key=str)], float)


def boot(G, i, j, rng):
    """percentile interval of 100 * sum(col i - col j) / sum(n) under multinomial reweighting of the units"""
    m = len(G); w = rng.multinomial(m, np.full(m, 1.0 / m), size=DRAWS)
    s = 100 * (w @ (G[:, i] - G[:, j])) / (w @ G[:, 0])
    return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))


def tcrit(df):
    """two-sided 95 % t quantile by bisection on the regularised incomplete beta (no scipy)"""
    def cdf(t):
        x = df / (df + t * t); a, b = df / 2.0, 0.5
        # continued fraction for I_x(a, b) (Lentz)
        lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
        if x > (a + 1) / (a + b + 2):
            return 0.5 + 0.5 * (1 - _bcf(1 - x, b, a) * math.exp(lb) / b) if False else 1 - 0.5 * (1 - math.exp(lb) * _bcf(1 - x, b, a) / b)
        return 1 - 0.5 * math.exp(lb) * _bcf(x, a, b) / a
    lo, hi = 0.0, 50.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < 0.975 else (lo, mid)
    return (lo + hi) / 2


def _bcf(x, a, b):
    tiny = 1e-300; c = 1.0; d = 1 - (a + b) * x / (a + 1); d = 1 / (d if abs(d) > tiny else tiny); h = d
    for m in range(1, 300):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 + num * d; d = 1 / (d if abs(d) > tiny else tiny); c = 1 + num / c; c = c if abs(c) > tiny else tiny; h *= d * c
    return h


def robust_t(G, i, j):
    """ratio estimator d = sum(diff) / sum(n) with cluster-robust (flight) variance, t with flights - 1 df -> (d, lo, hi, df)"""
    n = G[:, 0]; x = G[:, i] - G[:, j]; N = n.sum(); d = x.sum() / N; g = len(G)
    e = x - d * n; se = math.sqrt(g / (g - 1.0) * (e ** 2).sum()) / N; t = tcrit(g - 1)
    return 100 * d, 100 * (d - t * se), 100 * (d + t * se), g - 1


def main():
    rows, n_all = load(); rows4 = [r for r in rows if r[0] not in OUT4]
    L = []; ok = True
    def chk(name, got, want):
        nonlocal ok
        good = got == want; ok &= good
        L.append('| %s | %s | %s | %s |' % (name, want, got, 'PASS' if good else 'FAIL'))
    cnt = lambda R: tuple(int(sum(r[k] for r in R)) for k in (2, 3, 4))
    L += ['| count | note | second method | |', '|---|---|---|---|']
    chk('all rows joined (3 pickers)', n_all, 18571)
    chk('flat frames', len(rows), 1813); chk('flat fails sd / grid / dpp0.5', cnt(rows), (295, 247, 192))
    chk('flat frames, 4 flights out', len(rows4), 1112); chk('fails sd / grid / dpp0.5, 4 flights out', cnt(rows4), (90, 72, 52))
    disc = (sum(r[2] and not r[3] for r in rows), sum(r[3] and not r[2] for r in rows), sum(r[2] and r[3] for r in rows))
    chk('only sd fails / only grid fails / both', disc, (70, 22, 225))
    chk('flights with flat frames, all / 4 out', (len(groups(rows, 'flight')), len(groups(rows4, 'flight'))), (27, 23))
    rng = np.random.default_rng(SEED)
    L += ['', '| contrast | unit | flights | note | second method (%d draws) | largest end gap, pt | |' % DRAWS, '|---|---|---|---|---|---|---|']
    low4 = None
    for (con, unit, out), want in NOTE.items():
        G = groups(rows4 if out else rows, unit); i, j = (1, 2) if con == 'sd-grid' else (2, 3)
        lo, hi = boot(G, i, j, rng); gap = max(abs(lo - want[0]), abs(hi - want[1])); good = gap <= TOL; ok &= good
        if (con, unit, out) == ('sd-grid', 'flight', True): low4 = lo
        L.append('| %s | %s | %s | [%+.2f, %+.2f] | [%+.2f, %+.2f] (point %+.2f) | %.2f | %s |' % (
            con, 'whole flights' if unit == 'flight' else '20-frame blocks', '4 out' if out else 'all', want[0], want[1], lo, hi,
            100 * (G[:, i] - G[:, j]).sum() / G[:, 0].sum(), gap, 'PASS' if good else 'FAIL'))
    kill3 = low4 > 0; ok &= not kill3
    S = ['', '| contrast, 4 flights out | point | cluster-robust t interval | df |', '|---|---|---|---|']
    for con, (i, j) in (('sd - grid', (1, 2)), ('grid - dpp0.5', (2, 3))):
        S.append('| %s | %+.2f | [%+.2f, %+.2f] | %d |' % ((con,) + robust_t(groups(rows4, 'flight'), i, j)))
    # per-flight table
    fl = {}
    for r in rows:
        s = fl.setdefault(r[0], [0, 0, 0, 0]); s[0] += 1; s[1] += r[2]; s[2] += r[3]; s[3] += r[4]
    with open(os.path.join(REPO, 'results', 'audit', 'tier1_per_flight_2026-12-25.csv'), 'w') as f:
        f.write('flight,flat_n,sd_flat_fails,grid_flat_fails,dpp0.5_flat_fails,left_out_in_leave4\n')
        for k in sorted(fl):
            f.write('%s,%d,%d,%d,%d,%d\n' % ((k,) + tuple(fl[k]) + (int(k in OUT4),)))
    head = ['# Second-method recount of the tier-1 note (T97, run 2026-12-25)', '',
            '**Verdict: %s.**' % ('PASS: every count exact, every interval end within 0.10 pt, tier-1 whole-flight leave-4-out lower end %+.2f (not above 0), so the kill of the checked note stands' % low4 if ok else 'FAIL'), '',
            '- Checked: `results/audit/tier1_grid_vs_score_2026-12-23.md`. Tolerance fixed first: `tier1_second_method_rule_2026-12-25.md`.',
            '- Second method: `tools/tier1_second_method.py` (json + gzip + numpy; no import of the first script or `kpbench.stats`); the bootstrap reweights units by multinomial counts, %d draws, seed %d, 95 %% percentile.' % (DRAWS, SEED),
            '- Data: board rows `results/runs/raco_{sd,grid,dpp0.5}_K100_same_lg` (31 flights, K100, LightGlue, old `same` map: keyframes within 20 frames before or after). No ret10 or past-4 rows exist locally, so nothing here speaks for those two settings.',
            '- Flat = plane_frac >= 0.85; fail = no pose, > 25 cm or > 2 deg. Per-flight table: `results/audit/tier1_per_flight_2026-12-25.csv`.', '']
    tail = ['', '## Sensitivity line (labelled, does not change the verdict)', '',
            'Non-bootstrap interval: difference as a ratio of flight sums, variance from flight-level residuals, t quantile with flights - 1 degrees of freedom.'] + S + [
            '', '- Kill clause "tier-1 whole-flight leave-4-out lower end above 0": %s (lower end %+.2f).' % ('MET' if kill3 else 'NOT MET', low4)]
    open(os.path.join(REPO, 'results', 'audit', 'tier1_second_method_2026-12-24.md'), 'w').write('\n'.join(head + L + tail) + '\n')
    print('\n'.join(L + S)); print('VERDICT', 'PASS' if ok else 'FAIL')


if __name__ == '__main__':
    main()

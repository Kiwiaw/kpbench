"""F3 leave-one-flight-out of the K100 board comparisons of dpp0.5 (SUB2, dispatch 2026-11-29). [P] post hoc robustness read.

  python tools/f3_lofo.py [--out results/audit/2026-11-29_f3_lofo.md]

Question: does one flight carry the dpp0.5 result? Family = the 4 members of audit check C41 (flat vs grid, vs sd, vs cube0.5;
very flat vs cube0.5), all at K100, lg, board flights. For the full set and for every single flight removed: whole counts,
pooled difference (= n-weighted flight stratum mean), equal-weight mean of the per-flight rate differences, flights
better / worse with the one-sided sign p, exact two-sided sign-flip p2 of the per-flight count differences, Holm over the 4.
Own code path: rows and labels read here, fail = no pose or > 25 cm or > 2 deg, flat = plane_frac >= 0.85, very flat >= 0.95;
p2 by exact convolution of the +-|d| sums (toy: d = (-3, -1, +1): sums 5, 3, 3, 1 and their negatives, |sum| >= 3 in 6 of 8 patterns -> 0.75).
Dispatch kill: Holm significance vs grid (0.018) lost with any single flight removed -> 'not robust to one flight'.
"""
import argparse, gzip, json, os
from math import comb
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
INC = 'raco_dpp0.5_K100_same_lg'
FAM = [('flat vs grid', 'raco_grid_K100_same_lg', 0.85), ('flat vs sd', 'raco_sd_K100_same_lg', 0.85),
       ('flat vs cube0.5', 'raco_cube0.5_K100_same_lg', 0.85), ('very flat vs cube0.5', 'raco_cube0.5_K100_same_lg', 0.95)]
FRESH = ('raco_dpp0.5_K100_same_lg_g-dppr0.317a1.6b2.01t0.9-fresh', 'raco_cube0.5_K100_same_lg_g-cube0.5-fresh')
EXPECT = {'flat vs grid': (1813, 192, 247), 'flat vs sd': (1813, 192, 295), 'flat vs cube0.5': (1813, 192, 227)}


def fails(run):
    """-> {flight: {query: failed}}"""
    d = os.path.join(ROOT, 'results', 'runs', run); out = {}
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.json.gz'):
            rows = json.load(gzip.open(os.path.join(d, fn), 'rt'))['rows']
            out[fn[:-8]] = {int(r[1]): (r[2] is None or r[3] is None or r[2] > 25 or r[3] > 2) for r in rows}
    return out


def table(A, B, thr):
    """-> flights, n, fails dpp0.5, fails other (flights with >= 1 frame at plane_frac >= thr, queries paired)"""
    F, n, a, b = [], [], [], []
    for f in sorted(set(A) & set(B)):
        assert A[f].keys() == B[f].keys(), f
        lab = json.load(open(os.path.join(ROOT, 'results', 'labels', f + '.json')))
        qs = [q for q in A[f] if (lab.get(str(q), {}).get('plane_frac') or -1) >= thr]
        if qs:
            F.append(f); n.append(len(qs)); a.append(sum(A[f][q] for q in qs)); b.append(sum(B[f][q] for q in qs))
    return F, np.array(n), np.array(a), np.array(b)


def p2_exact(d):
    """two-sided sign-flip p of integer per-flight diffs: P(|sum of +-|d_i|| >= |sum d|), exact by convolution"""
    x = [abs(int(v)) for v in d if v]; dist = {0: 1}
    for v in x:
        nd = {}
        for s, c in dist.items():
            nd[s + v] = nd.get(s + v, 0) + c; nd[s - v] = nd.get(s - v, 0) + c
        dist = nd
    obs = abs(int(np.sum(d)))
    return sum(c for s, c in dist.items() if abs(s) >= obs) / 2 ** len(x)


def holm(p):
    """Holm step-down adjusted p (toy: (0.01, 0.04, 0.03) -> (0.03, 0.06, 0.06))"""
    o = np.argsort(p); adj = np.empty(len(p)); run = 0.0
    for k, i in enumerate(o):
        run = max(run, (len(p) - k) * p[i]); adj[i] = min(1.0, run)
    return adj


def stats(n, a, b):
    d = a - b; r = (a - b) / n; bet, wor = int((d < 0).sum()), int((d > 0).sum())
    sp = sum(comb(bet + wor, i) for i in range(bet, bet + wor + 1)) / 2 ** (bet + wor) if bet + wor else 1.0
    return dict(n=int(n.sum()), a=int(a.sum()), b=int(b.sum()), pooled=100 * d.sum() / n.sum(), eq=100 * r.mean(), bet=bet, wor=wor, sp=sp, p2=p2_exact(d))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'audit', '2026-11-29_f3_lofo.md')); a_ = ap.parse_args()
    assert abs(p2_exact([-3, -1, 1]) - 0.75) < 1e-12 and np.allclose(holm(np.array([0.01, 0.04, 0.03])), [0.03, 0.06, 0.06])
    I = fails(INC); T = {name: table(I, fails(run), thr) for name, run, thr in FAM}
    full = {k: stats(*T[k][1:]) for k in T}; hf = holm(np.array([full[k]['p2'] for k in T]))
    flights = sorted(set(f for k in T for f in T[k][0]))
    L = ['# F3: leave-one-flight-out of the K100 dpp0.5 comparisons (SUB2, 2026-11-29) [P]', '',
         'Script: tools/f3_lofo.py (own row reader, exact sign-flip p2, Holm over the 4 C41 members). Runs: %s vs %s (board, lg).'
         % (INC, ', '.join(sorted(set(r for _, r, _ in FAM)))),
         'Terms: pooled = (fails dpp0.5 - fails other) / frames, in points (it equals the n-weighted flight-stratified difference);'
         ' eq-wt = plain mean of the per-flight rate differences (every flight counts the same); p2 = two-sided flight sign-flip p'
         ' on count differences; Holm = p2 adjusted for the 4 members. Negative = dpp0.5 fails less.', '',
         '## Full set', '', '| member | flights | n | dpp0.5 | other | pooled pt | eq-wt pt | flights better / worse (sign p) | p2 | Holm |', '|---|---|---|---|---|---|---|---|---|---|']
    okc = True
    for (k, s), h in zip(full.items(), hf):
        L.append('| %s | %d | %d | %d | %d | %+.2f | %+.2f | %d / %d (%.4f) | %.6f | %.5f |' % (k, len(T[k][0]), s['n'], s['a'], s['b'], s['pooled'], s['eq'], s['bet'], s['wor'], s['sp'], s['p2'], h))
        okc = okc and (k not in EXPECT or (s['n'], s['a'], s['b']) == EXPECT[k])
    L += ['', 'Counts vs the committed numbers (192 / 227 / 247 / 295 of 1813): %s. Reference C41 (results/audit/2026-11-14.md): p2 0.006104 / 0.003784 / 0.03857 / 0.1045, Holm 0.01831 / 0.01514 / 0.07715 / 0.1045.' % ('MATCH' if okc else 'MISMATCH'), '']
    # share of each gap per flight
    L += ['## Which flight carries the gap', '', '| member | gap (fails) | largest single flight | its diff | share of gap | second | share |', '|---|---|---|---|---|---|---|']
    for k in T:
        F, n, a, b = T[k]; d = a - b; o = np.argsort(d); g = d.sum()
        L.append('| %s | %d | %s | %+d (n %d: %d vs %d) | %.0f %% | %s (%+d) | %.0f %% |' % (k, g, F[o[0]], d[o[0]], n[o[0]], a[o[0]], b[o[0]], 100 * d[o[0]] / g, F[o[1]], d[o[1]], 100 * d[o[1]] / g))
    L.append('')
    worst = {}
    for k in T:
        F, n, a, b = T[k]
        L += ['## LOFO: %s' % k, '', '| flight left out | n | dpp0.5 | other | pooled pt | eq-wt pt | better / worse (sign p) | p2 | Holm (4 members, same flight out) |', '|---|---|---|---|---|---|---|---|---|']
        hs = []
        for f in flights:
            ps = []
            for k2 in T:
                F2, n2, a2, b2 = T[k2]; m = np.array([x != f for x in F2]); ps.append(p2_exact((a2 - b2)[m]))
            h = holm(np.array(ps))[list(T).index(k)]; m = np.array([x != f for x in F]); s = stats(n[m], a[m], b[m]); hs.append((h, f, s))
            L.append('| %s%s | %d | %d | %d | %+.2f | %+.2f | %d / %d (%.4f) | %.5f | %.5f |' % (f, '' if f in F else ' (no frames here)', s['n'], s['a'], s['b'], s['pooled'], s['eq'], s['bet'], s['wor'], s['sp'], s['p2'], h))
        worst[k] = (min(hs)[:2], max(hs)[:2], sum(h >= 0.05 for h, _, _ in hs), len(hs), min(s['pooled'] for _, _, s in hs), max(s['pooled'] for _, _, s in hs))
        L.append('')
    L += ['## Summary', '', '| member | full Holm | LOFO Holm min (flight out) | LOFO Holm max (flight out) | flights whose removal gives Holm >= 0.05 | pooled range pt |', '|---|---|---|---|---|---|']
    for k, h in zip(T, hf):
        w = worst[k]; L.append('| %s | %.5f | %.5f (%s) | %.5f (%s) | %d of %d | %+.2f to %+.2f |' % (k, h, w[0][0], w[0][1], w[1][0], w[1][1], w[2], w[3], w[4], w[5]))
    g = worst['flat vs grid']
    L += ['', 'Dispatch kill (Holm significance vs grid lost with any single flight removed): %s'
          % ('MET (%d of %d removals, worst %.5f without %s) -> wording "not robust to one flight"' % (g[2], g[3], g[1][0], g[1][1]) if g[2] else 'NOT MET (worst Holm %.5f without %s; all %d removals stay < 0.05)' % (g[1][0], g[1][1], g[3]))]
    # FRESH-1 (13 flights, single endpoint dpp0.5 vs cube0.5 K100: no Holm family) - where the '55 %' objection lives
    F, n, a, b = table(fails(FRESH[0]), fails(FRESH[1]), 0.85); d = a - b; o = np.argsort(d); s = stats(n, a, b)
    lo = sorted((p2_exact(np.delete(d, j)), F[j], 100 * np.delete(d, j).sum() / np.delete(n, j).sum(), int(np.delete(a, j).sum()), int(np.delete(b, j).sum()), int(np.delete(n, j).sum())) for j in range(len(F)))
    L += ['', '## FRESH-1 flat, dpp0.5 vs cube0.5 K100 (%s vs %s)' % FRESH, '',
          'Full: %d flights, %d vs %d of %d, pooled %+.2f pt, eq-wt %+.2f pt, flights better / worse %d / %d (sign p %.4f), p2 %.4f.' % (len(F), s['a'], s['b'], s['n'], s['pooled'], s['eq'], s['bet'], s['wor'], s['sp'], s['p2']),
          'Largest single flight: %s, %+d of the %+d gap = %.0f %% (n %d: %d vs %d); second %s %+d = %.0f %%.' % (F[o[0]], d[o[0]], d.sum(), 100 * d[o[0]] / d.sum(), n[o[0]], a[o[0]], b[o[0]], F[o[1]], d[o[1]], 100 * d[o[1]] / d.sum()), '',
          '| flight left out | n | dpp0.5 | cube0.5 | pooled pt | p2 |', '|---|---|---|---|---|---|']
    L += ['| %s | %d | %d | %d | %+.2f | %.4f |' % (f, nn, aa, bb, pw, pp) for pp, f, pw, aa, bb, nn in sorted(lo, key=lambda t: t[1])]
    L += ['', 'LOFO p2 range %.4f (without %s) to %.4f (without %s); %d of %d removals give p2 >= 0.05. Reference T44: 0.0312 to 0.1016.' % (lo[0][0], lo[0][1], lo[-1][0], lo[-1][1], sum(t[0] >= 0.05 for t in lo), len(lo))]
    open(a_.out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    for l in L:
        if not l.startswith('| ') or 'LOFO' in l or l.count('|') < 9 or l.startswith('| flat') or l.startswith('| very'):
            print(l)


if __name__ == '__main__':
    main()

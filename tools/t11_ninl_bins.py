"""T11 step 1 (20 Dec 2026): row inventory + frozen n_inl bins for the K100 board (raco, same map, LightGlue).

  python tools/t11_ninl_bins.py      -> results/main/t11_ninl_bins.json (frozen edges) + table on stdout

Bins: quartile edges of n_inl over the pooled FLAT rows (plane_frac >= 0.85) of the 4 board pickers, equal weight
(1813 x 4 = 7252 rows); a row with no pose / n_inl None counts as n_inl 0. Each picker's row is binned by its OWN n_inl,
so bins are descriptive (different frames per picker), not a paired contrast. Edges are written once; a later run
refuses to overwrite them (frozen) and only re-prints the table.
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.audit import run_rows, labels, flat_of
from kpbench.stats import fail_flags, per_flight
from kpbench.bench import COLS
from kpbench.data import FLIGHTS

P = ['dpp0.5', 'cube0.5', 'grid', 'sd']
OUT = 'results/main/t11_ninl_bins.json'
I = COLS.index('n_inl')


def main():
    lab = labels(); D = {}
    print('inventory (K100 same lg, 31 board flights):')
    for p in P:
        rows = run_rows('raco_%s_K100_same_lg' % p)
        nf = len({r[0] for r in rows}); nn = sum(r[I] is None for r in rows)
        n = np.array([r[I] or 0 for r in rows], float); fl = flat_of(rows, lab); F = fail_flags(rows)
        D[p] = (n, fl, F, np.array([r[0] for r in rows]))
        print('  %-8s rows %d flights %d/%d n_inl None %d flat %d' % (p, len(rows), nf, len(FLIGHTS), nn, fl.sum()))
    if os.path.isfile(OUT):
        edges = json.load(open(OUT))['edges']; print('edges FROZEN from', OUT, edges)
    else:
        pool = np.concatenate([D[p][0][D[p][1]] for p in P])
        edges = [float(e) for e in np.quantile(pool, [0.25, 0.5, 0.75])]
        json.dump(dict(created='2026-12-20', rule='quartiles of n_inl over pooled flat rows of dpp0.5/cube0.5/grid/sd K100 same lg; '
                       'bin i = n_inl in (edge[i-1], edge[i]]; None -> 0', edges=edges, n_pool=int(len(pool))), open(OUT, 'w'), indent=1)
        print('edges written', edges)
    lo = [-np.inf] + edges; hi = edges + [np.inf]
    print('\n| picker | ' + ' | '.join('bin %d (%s, %s]' % (i + 1, '%g' % lo[i], '%g' % hi[i]) for i in range(4)) + ' |')
    print('|---|' + '---|' * 4)
    for p in P:
        n, fl, F, _ = D[p]; c = []
        for i in range(4):
            m = fl & (n > lo[i]) & (n <= hi[i])
            c.append('%d / %d = %.1f %%' % (F[m].sum(), m.sum(), 100 * F[m].mean() if m.sum() else float('nan')))
        print('| %s | %s |' % (p, ' | '.join(c)))
    print('\nflat frames per bin per picker (min): %d' % min(((D[p][1]) & (D[p][0] > lo[i]) & (D[p][0] <= hi[i])).sum()
                                                       for p in P for i in range(4)))
    print('flights with >= 1 flat frame per bin (dpp0.5): %s' % [len(set(D['dpp0.5'][3][D['dpp0.5'][1] & (D['dpp0.5'][0] > lo[i]) & (D['dpp0.5'][0] <= hi[i])]))
                                                             for i in range(4)])


if __name__ == '__main__':
    main()

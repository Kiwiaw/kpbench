"""Stratified paired block bootstrap for a pooled flat set made of disjoint halves (obj2 pool: board 1813 flat +
FRESH-1 2075 flat, 0 shared flights; prereg results/main/obj2_pool_prereg_2026-12-10.md). Code only, no gate verdict:
kpbench/stats.py (gate rule) is not changed. Self-test: tools/pool_selftest.py.

Each stratum keeps its own block count in every draw (blocks resampled with replacement inside the stratum), so the
two halves' base rates (10.6 % vs 2.99 %) never mix through resampling. Estimate = frame-share weighted sum of the
per-stratum differences, which equals the plain pooled paired difference at the point estimate.
"""
import numpy as np
from .stats import N_BOOT


def strat_paired_diff(fa, fb, blocks, strata, n_boot=N_BOOT, seed=0):
    """candidate fa - incumbent fb (0/1 per query, same order) in points, blocks resampled inside each stratum.
    -> (diff, lo95, hi95); hi95 = one-sided 97.5 % bound, as stats.paired_diff"""
    fa = np.asarray(fa, float); fb = np.asarray(fb, float); blocks = np.asarray(blocks); strata = np.asarray(strata)
    assert len(fa) == len(fb) == len(blocks) == len(strata)
    rng = np.random.default_rng(seed); N = len(fa); tot = np.zeros(n_boot)
    for s in sorted(set(strata.tolist())):
        m = strata == s
        _, inv = np.unique(blocks[m], return_inverse=True); k = inv.max() + 1
        d = np.bincount(inv, fa[m] - fb[m], k); c = np.bincount(inv, None, k)
        pick = rng.integers(0, k, (n_boot, k))
        tot += (m.sum() / N) * d[pick].sum(1) / c[pick].sum(1)      # stratum share x resampled stratum diff
    return 100 * (fa - fb).mean(), float(np.quantile(100 * tot, 0.025)), float(np.quantile(100 * tot, 0.975))

# T59 read-out script: synthetic self-test (engineer 2026-12-01). Tooling only, no flight data, no value read

Gist: tools/t59_readout.py runs the one T59 read exactly as pre-registered (results/sub3/mediation_prereg_2026-11-26.md + 30 Nov addendum). On synthetic dumps it passes a planted trend, rejects a null and refuses an empty bin.

- Why a new script: tools/t33_readout.py (86d7034a) already reads spread and the point estimate d, but has no flight bootstrap, no PASS/KILL rule and no empty-bin stop. t59_readout.py imports its read_flight / hull_area / BINS / t59 unchanged and adds those three parts.
- Rule as coded: flat = plane_frac >= 0.85; drop n_inl < 6 or no pose; bins [6,15) [15,30) [30,60) [60,inf); median split per bin (low <= median); d = bin-size-weighted mean of fail % low - fail % high; flight-cluster bootstrap (all arms of a flight together), 10000 draws, seed 0, 95 % percentile CI; PASS = CI lower bound > 0 AND d > 0 in >= 3 of 4 bins, else KILL. An empty bin (or empty low/high side) -> "NOT EVALUABLE", exit 2.
- Cross-check: the point estimate equals tools/t33_readout.py t59() on the same rows (assert in the read path; held in all 3 cases).
- Synthetic set: dump format of kpbench.run --save-picks --save-inliers, 13 flights (FRESH-1 size) x 3 arms (dpp0.5, cube0.5, dpp2d120a1) x 160 queries, 10 % non-flat, 5 % no-pose, spread ~ U(0.1, 0.9) planted exactly, per-flight fail offset sd 5 pt. Run: `python tools/t59_readout.py --self-test` (through the CLI, 25 s).

| case | planted | used / dropped | d per bin (pt) | d (pt) | 95 % CI | bins d > 0 | verdict | exit | expected |
|---|---|---|---|---|---|---|---|---|---|
| (a) trend | about +16 pt | 5370 / 264 | +15.36, +16.40, +13.99, +15.91 | +15.40 | [+13.45, +18.49] | 4 of 4 | PASS | 0 | PASS -> OK |
| (b) null | 0 | 5370 / 264 | +1.15, +1.18, -0.19, -0.16 | +0.50 | [-1.53, +3.36] | 2 of 4 | KILL | 0 | not PASS -> OK |
| (c) no n_inl >= 60 | about +16 pt | 5308 / 284 | +14.50, +16.19, +14.41, n/a | +15.01 | n/a | 3 of 4 | NOT EVALUABLE: bin [60,inf) empty | 2 | NOT EVALUABLE -> OK |

Self-test: **PASS** (3 of 3). Prereg rule unchanged. Catch: one null seed only, so this shows the rule is wired right, not its false-pass rate. In a bootstrap draw an emptied bin is left out of that draw's weighted mean (the prereg does not say; the real read stops earlier if a bin is empty).

Read command once the t59-fresh1 dump exists: `python tools/t59_readout.py --runs results/runs --arms <dpp0.5 id>,<cube0.5 id>,<dpp2d120a1 id>`.

# obj2 pool: stratified paired block bootstrap, synthetic self-test (13 Dec 2026, dispatch 2026-12-13T13:10 MAIN)

**Result:** PASS on synthetic data.
- Null: rejects 1.8 % and 3.5 % of 400 sims (limit 5 %).
- Planted 1.28 pt drop: found in 400/400 sims at both pairing levels.
- No real rows were used and there is no gate verdict.
- SUB2 reviews the code before any real number goes through it.

Code: `kpbench.pool.strat_paired_diff(fa, fb, blocks, strata)`. kpbench/stats.py is not changed.
- Blocks are resampled inside each stratum. Each stratum keeps its own block count in every draw.
- Estimate = frame-share weighted sum of the stratum differences.
- At the point estimate this equals the plain pooled paired difference (asserted in the test).

Synthetic set (tools/pool_selftest.py):
- Stratum A: 31 flights, 1813 flat frames, 10.6 % fail.
- Stratum B: 13 flights, 2075 flat frames, 2.99 % fail.
- Per-flight rates are drawn from a Beta with concentration 20. Each flight is one block.
- Candidate flag = the incumbent's flag with probability `keep`, else redrawn.
- keep 0.70 matches the board overlap: 172 frames fail under both dpp0.5 and grid, out of 247 grid fails.
- Reject = one-sided 97.5 % upper bound < 0 (gate route A). 1000 bootstrap draws per sim.

| case | keep | mean diff pt | mean hi95 | reject strat | reject unstrat |
|---|---|---|---|---|---|
| null | 0.80 | +0.004 | +0.462 | 0.018 | 0.015 |
| null | 0.70 | +0.008 | +0.572 | 0.035 | 0.033 |
| planted -1.28 pt (19.6 % rel. per half) | 0.80 | -1.290 | -0.867 | 1.000 | 1.000 |
| planted -1.28 pt | 0.70 | -1.274 | -0.744 | 1.000 | 1.000 |

**Catch**
- The planted effect is the same relative drop on every flight. With no flight-to-flight spread in the effect, the 100 % power is optimistic.
- Real gates show mixed flights (for example 3 better, 5 worse).
- So this checks correctness and null calibration. It is not a power estimate, and the 1.08-1.28 pt detection figure stays [P].
- Stratified and unstratified rejection rates are about the same here. Stratifying matters for coverage when the halves differ, not for power in this setting.

Kill (dispatch) not met: the null stays at or below 5 %, and the planted drop is found.

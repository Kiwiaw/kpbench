# Tier 1: score ranking (sd) minus grid on the board, robustness to single flights

**Verdict: KILL MET, through the leave-4-flights-out interval (+1.62 [-0.16, +3.40], includes 0).** The full-board interval stays above 0.

Post hoc robustness check on the 31 board flights; DEV flights are part of the board.

- Computed: on the same flat frames, how much more often localisation fails with the 100 best-scored keypoints (sd) than with the 100 keypoints spread by a grid. Positive = grid better.
- Files: `results/runs/raco_{sd,grid,dpp0.5}_K100_same_lg/*.json.gz` (31 flights each, LightGlue, same map) and `results/labels/*.json`.
- Flat = plane_frac >= 0.85. Fail = no pose, > 25 cm or > 2 deg. Rows paired by (flight, query).
- Rule: `results/audit/tier1_rule_2026-12-23.md`. Script: `tools/tier1_grid_vs_score.py` (does not import `kpbench.stats`).
- Self-check passed: sd 295, grid 247, dpp0.5 192 flat fails of 1813.
- Interval = 95 % percentile, 10000 draws, seed 0, whole flights redrawn with replacement (27 of the 31 flights have flat frames).

| check | sd minus grid | detail |
|---|---|---|
| 1. full board | **+2.65 [+1.14, +3.89]** pt | 295 vs 247 of 1813, 27 flights |
| 2. 4 heaviest flights out | **+1.62 [-0.16, +3.40]** pt | 90 vs 72 of 1112, 23 flights |
| 3. leave one flight out | +2.29 to +2.92 pt | lowest without oldtown/P003 (moves it most, -0.36), highest without hospital/P046; no sign flip |
| 4. flights, grid better / worse / tied | 9 / 3 / 15 | exact sign test p = 0.073 one-sided, 0.146 two-sided |
| 4b. same, 4 flights out | 5 / 3 / 15 | p = 0.363 one-sided, 0.727 two-sided |
| 5. 4-past-keyframes map | missing | no local sd or grid rows |
| 5. retrieval-top-10 map | missing | no local sd or grid rows |
| paired fails | 70 / 22 / 225 | only sd fails / only grid fails / both fail |

The 4 flights left out are those of tier 2: hospital/P041, hospital/P043, oldtown/P001, oldtown/P007 (701 flat frames).

## Kill check

| clause of the rule | numbers | result |
|---|---|---|
| leave-4-flights-out interval includes 0 | [-0.16, +3.40] | **MET** |
| full-board interval includes 0 | [+1.14, +3.89] | NOT MET |
| one flight's removal flips the sign | lowest value +2.29 | NOT MET |

The first two are joined by "or", so the kill is **MET**. By the rule: the tier-1 TartanAir claim is dropped, ed. 58 states it, and it goes back for a go / no-go. The "one-flight dependent" label does not apply.

## Next to tier 2

| contrast | full board | 4 flights out |
|---|---|---|
| tier 1: sd - grid (whole flights) | +2.65 [+1.14, +3.89] | +1.62 [-0.16, +3.40], 90 vs 72 of 1112 |
| tier 2: grid - dpp0.5 (as quoted) | +3.03 [+1.43, +4.78] | +1.80 [+0.33, +3.65], 72 vs 52 of 1112 |

**These two rows do not use the same resampling unit.** The quoted tier-2 intervals redraw 20-frame blocks inside flights, not whole flights. Both units for both tiers (10000 draws, not part of the rule):

| contrast | unit | full board | 4 flights out |
|---|---|---|---|
| sd - grid | whole flights | [+1.14, +3.89] | [-0.16, +3.40] |
| sd - grid | 20-frame blocks | [+1.48, +4.00] | [+0.09, +3.41] |
| grid - dpp0.5 | whole flights | [+1.32, +4.88] | [+0.14, +4.06] |
| grid - dpp0.5 | 20-frame blocks | [+1.43, +4.78] | [+0.29, +3.90] |

- The kill depends on the unit: with 20-frame blocks the tier-1 leave-4-out interval just clears 0. The rule says "whole flights", so the whole-flight interval decides. Its bracket "(true flight blocks as in T93)" points to the 20-frame-block code, so the wording is not fully clean.
- It does not depend on the random draw: over seeds 0-19 the whole-flight lower end stays between -0.22 and -0.14, and the 20-frame-block one between +0.09 and +0.17 (one-off check, not in the script).
- The quoted tier-2 [+0.33, +3.65] comes from 1000 draws; 10000 draws give [+0.29, +3.90], as in `oracle_t80_2026-12-22.md`.
- Reading: with 4 flights out the difference is still positive but no longer separated from 0. This is missing evidence, not evidence of no difference.

# Second-method recount of the tier-1 note (T97, run 2026-12-25)

**Verdict: PASS: every count exact, every interval end within 0.10 pt, tier-1 whole-flight leave-4-out lower end -0.17 (not above 0), so the kill of the checked note stands.**

- Checked: `results/audit/tier1_grid_vs_score_2026-12-23.md`. Tolerance fixed first: `tier1_second_method_rule_2026-12-25.md`.
- Second method: `tools/tier1_second_method.py` (json + gzip + numpy; no import of the first script or `kpbench.stats`); the bootstrap reweights units by multinomial counts, 20000 draws, seed 20261225, 95 % percentile.
- Data: board rows `results/runs/raco_{sd,grid,dpp0.5}_K100_same_lg` (31 flights, K100, LightGlue, old `same` map: keyframes within 20 frames before or after). No ret10 or past-4 rows exist locally, so nothing here speaks for those two settings.
- Flat = plane_frac >= 0.85; fail = no pose, > 25 cm or > 2 deg. Per-flight table: `results/audit/tier1_per_flight_2026-12-25.csv`.

| count | note | second method | |
|---|---|---|---|
| all rows joined (3 pickers) | 18571 | 18571 | PASS |
| flat frames | 1813 | 1813 | PASS |
| flat fails sd / grid / dpp0.5 | (295, 247, 192) | (295, 247, 192) | PASS |
| flat frames, 4 flights out | 1112 | 1112 | PASS |
| fails sd / grid / dpp0.5, 4 flights out | (90, 72, 52) | (90, 72, 52) | PASS |
| only sd fails / only grid fails / both | (70, 22, 225) | (70, 22, 225) | PASS |
| flights with flat frames, all / 4 out | (27, 23) | (27, 23) | PASS |

| contrast | unit | flights | note | second method (20000 draws) | largest end gap, pt | |
|---|---|---|---|---|---|---|
| sd-grid | whole flights | all | [+1.14, +3.89] | [+1.13, +3.91] (point +2.65) | 0.02 | PASS |
| sd-grid | whole flights | 4 out | [-0.16, +3.40] | [-0.17, +3.44] (point +1.62) | 0.04 | PASS |
| sd-grid | 20-frame blocks | 4 out | [+0.09, +3.41] | [+0.09, +3.45] (point +1.62) | 0.04 | PASS |
| grid-dpp0.5 | 20-frame blocks | all | [+1.43, +4.78] | [+1.44, +4.78] (point +3.03) | 0.01 | PASS |
| grid-dpp0.5 | whole flights | 4 out | [+0.14, +4.06] | [+0.13, +4.07] (point +1.80) | 0.01 | PASS |

## Sensitivity line (labelled, does not change the verdict)

Non-bootstrap interval: difference as a ratio of flight sums, variance from flight-level residuals, t quantile with flights - 1 degrees of freedom.

| contrast, 4 flights out | point | cluster-robust t interval | df |
|---|---|---|---|
| sd - grid | +1.62 | [-0.37, +3.61] | 22 |
| grid - dpp0.5 | +1.80 | [-0.32, +3.92] | 22 |

- Kill clause "tier-1 whole-flight leave-4-out lower end above 0": NOT MET (lower end -0.17).

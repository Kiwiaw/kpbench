# Candidate 14: coverage of the metric across pickers (T95, run 2026-12-25)

**Verdict: kill NOT met.** Every picker is scored on >= 95 % of the frames and 93.6 % are scored under all three. One flag: on flat frames the shared coverage is 80 %.

- Rule, written first: `cand14_coverage_rule_2026-12-25.md` (kill: any picker < 90 % of 530, or all three < 85 %).
- Run: hospital/P041, 530 queries (153 flat), K100, LightGlue, PnP seed 0, map setting `same` only (`ret10` / `past4` not run), clean worktree, scratch results folder. One flight: a coverage count, not a result.
- Script: `tools/cand14_coverage.py`. Only counts were printed; no metric value and no link between the metric (or its missingness) and pose failure was looked at.
- Scored = pose found, >= 4 inliers with depth, P > 0 (as `tools/sub1_cand14_score.py`).

| picker | frames scored of 530 | share | unscored, flat | unscored, not flat |
|---|---|---|---|---|
| grid | 513 | 96.8 % | 13 | 4 |
| sd (score ranking) | 505 | 95.3 % | 21 | 4 |
| dpp0.5 | 523 | 98.7 % | 5 | 2 |
| **scored under all three** | **496** | **93.6 %** | 30 | 4 |

- grid 513 equals the seed-0 count of the 24 Dec retest (513 / 509 / 512).
- Flag: of the 153 flat frames, 123 (80.4 %) are scored under all three; 30 of the 34 frames lost to the shared-frame rule are flat. The kill line counts all 530 frames, so it is not met, but the bins that decide the read sit in the flat frames. Whether the flat share needs its own threshold is a design choice for the next addendum, before any real row.
- Missing-value rule (addendum 5, fixed before this run): unscored frames dropped and counted per run; picker comparisons use only frames scored under all pickers of the comparison; no fill-in value.
- Still owed: Euler rows (K100, 8.3 GPU-h per map setting [P]), then the analyst read.

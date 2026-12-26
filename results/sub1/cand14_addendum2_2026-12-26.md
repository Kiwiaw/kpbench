# Candidate 14: addendum 2 (missing values) + coverage in ret10 / past4 (26 Dec 2026, T95)

Candidate 14 = log of the smallest pose-Hessian eigenvalue per inlier. It is defined only when a pose was found, at least 4
inliers have depth and the eigenvalue is positive. No value of the metric was opened or written tonight.

## Addendum 2 (text fixed in results/main/kill_lines_2026-12-26.md, commit 6e0819c3, before any count)
- Primary read = ALL frames; an undefined frame is scored as the WORST value (below every defined frame, ties among them).
- Complete-case read (frames defined under all pickers of the comparison) = labelled sensitivity line.
- Flat frames reported with both reads.
- Sign disagreement between the two reads on any pre-registered rule = NOT EVALUABLE for that rule.
This replaces the complete-case default of addendum 5 (25 Dec) for the primary read.

## Coverage in the two map settings: NOT EVALUABLE exactly, bounded from above
The saved MICRO rows (kpbench.evaluate) lack the fields the metric needs: `picks` (pixel positions of the picks) and
`onplane[q][4]` / `onplane[q][5]` (pick depths and inlier index list; the rows hold 3 on-plane fields, not 6). Those are
written only by `kpbench.run --save-picks --save-inliers`. No re-run tonight (dispatch).

What the rows do give (`tools/cand14_coverage_bound.py`, counts only): a frame with no pose or fewer than 4 inliers is
certainly undefined, so the count of the remaining frames is an UPPER bound on coverage. MICRO = 393 flat frames, K100, LightGlue.

| picker | ret10: certainly undefined | ret10: at most defined | past4: certainly undefined | past4: at most defined |
|---|---|---|---|---|
| grid | 25 | 368 | 72 | 321 |
| sd | 31 | 362 | 69 | 324 |
| dpp0.5 | 8 | 385 | 54 | 339 |
| cube0.5 | 31 | 362 | 86 | 307 |
| under grid, sd, dpp0.5 together | | at most 354 (90.1 %) | | at most 292 (74.3 %) |
| under all four | | at most 339 (86.3 %) | | at most 272 (69.2 %) |

Every certainly-undefined frame is a "no pose" frame, and every one is a pose failure (0 undefined frames with a good pose).

## Kill line (shared coverage under 90 % = under 354 of 393)
- past4: **MET for certain** (at most 292 with three pickers, 272 with four). The held cand14 K100 item is not released in past4.
- ret10: with the four pickers named in the kill line, **MET** (at most 339). With grid, sd, dpp0.5 only, the bound sits
  exactly on the line (at most 354); the true value needs the inlier sets.
- Scope: these are flat frames only (MICRO). On all frames of hospital/P041 with the old map, coverage was 496 of 530 (93.6 %),
  flat 123 of 153 (80.4 %).

Consequence: under addendum 2 the primary read scores 14 to 31 % of flat frames as "worst" purely because no pose was found.
On those frames the metric equals the failure flag, so any rule that relates the metric to pose failure is partly circular
on flat frames. That has to be handled in a further addendum before the K100 item is released in either setting.

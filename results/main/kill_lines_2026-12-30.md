# Kill lines, 30 Dec 2026 engineer session (committed before any number of today)

MICRO = 393 flat queries (oldtown/P001 240 + hospital/P041 153), RaCo candidates, LightGlue, laptop GPU, both map settings
(ret10 = retrieval top 10, past4 = 4 most recent past keyframes), pose rule 2 deg / 25 cm. Two flights: screening only, no verdict.
A stored count that does not reproduce exactly -> rows frozen (SUB2), nothing reported.
One script (tools/eng_2026-12-30.py), one independent recount (tools/recount_2026-12-30.py, json + gzip only).
Dispatch 30 Dec 13:20. Laptop only: GitHub and Euler unreachable, commits stay local.

## MAIN, T97 follow-up: outlier-ratio probe (run first)
- Frames: the all-rule fails at K100 (70 ret10 = 42 / 2 / 26, 136 past4 = 39 / 24 / 73; groups must reproduce), matched again at
  unlimited K (every cached candidate, query and map), this time keeping the LightGlue confidence of every match.
  Freeze checks: passes at unlimited K = 4 of 70 / 6 of 136, frames with >= 12 true matches = 28 / 31 (stored 29 Dec).
- True match = map point projected with the TRUE pose lands within 3 px of the matched pixel (evaluate.gt_consistent).
- (a) Oracle filter: on the frames with >= 12 true matches, the solver (bench.pnp, seed 0) gets ONLY the true matches; count passes.
  Toy: 1700 matches, 25 true -> the solver sees 25. This arm uses the true pose: an upper bound, never a method.
  KILL: fewer than 14 of 28 ret10 pass -> "outlier-ratio limit" is not printed, the floor stays "unsolved at any budget", line closed.
- (b) Realisable filter: on all 70 / 136 frames keep the N = 50 / 100 / 200 matches with the highest LightGlue confidence
  (fewer if the frame has fewer), solver seeds 1, 2, 3 (seed 0 printed next to them). Cell = N; cell value = the MEDIAN pass count
  over seeds 1-3. Toy: N = 100, seeds pass 9 / 11 / 12 -> cell value 11.
  KILL: the best cell rescues fewer than 10 of 70 ret10 (twice the re-seed noise of 5 of 70) -> diagnosis only, no MAIN candidate.
  10 or more -> the match-confidence filter is re-dispatched as a MAIN candidate (DEV gate only with Euler). Printed with it:
  the true share among the kept N (median per cell).
- (c) One line: the 28 / 31 count again at >= 6 and >= 20 true matches (no kill, description).
- Output: results/main/outlier_ratio_micro.md, label "screening".

## SUB2, T101 follow-up: flat-definition sweep, all-fail share, objection 23 (CPU, stored rows)
- (a) The stored ret10 / past4 MICRO rows hold only frames with plane share >= 0.85, so in the two real map settings only STRICTER
  definitions can be read: plane share >= 0.85 (393), 0.90, 0.95, 0.98, at the audited 2 deg / 25 cm. LOOSER definitions (>= 0.55,
  0.70, 0.80) only from the stored board rows of the two MICRO flights on the old map (keyframes within 20 frames, future frames
  included), labelled as such. Pickers: dpp0.5, cube0.5, grid, sd (score ranking).
- (b) All-rule-fail share (frames failed by all four rules / fails of dpp0.5) in each of the 18 threshold cells of 29 Dec and in
  each flat-definition cell. Cells where dpp0.5 has fewer than 20 fails are printed but not judged.
  KILL (a, b): the share leaves 60-90 % in any judged cell, or dpp0.5 < grid < sd flips in any flat-definition cell
  -> printed as definition-dependent, with the range.
- (c) Objection 23, stored board rows (31 flights, old map, K100): per flight flat fail % of grid minus dpp0.5 (flights with
  >= 1 flat frame), flight-equal mean, exact-or-100000-draw sign-flip test on the per-flight differences (two-sided), plus the
  counts check 192 / 247 of 1813 (freeze if not exact).
  KILL: sign-flip p > 0.05 -> dpp0.5 vs grid is printed as "not significant at flight level".
- Output: appended to results/main/e2_threshold_sweep_micro.md; results/audit/obj23_flight_equal.md.

## SUB3, T102 follow-up: true-match share per rule (last; rolls on if not reached)
- Per frame at K100: number of true matches and true share of the returned matches, four rules (dpp0.5, cube0.5, grid, sd), both map
  settings. Stored for dpp0.5 and grid (_pg rows, 28 Dec); cube0.5 and sd are re-run with --save-gt on the laptop GPU
  (freeze: their flat-fail counts must equal the stored rows: cube0.5 101 ret10, sd 143 / 195).
- Report: medians per rule, paired differences dpp0.5 - cube0.5 and dpp0.5 - grid of the true share (frames with >= 1 match under
  both rules) with 20-frame blocks (10000 draws) and per flight; fail rate split by on-plane share above / below the median.
  KILL: the block interval of the true-share difference dpp0.5 - cube0.5 (ret10) includes 0, or the two flights disagree in sign
  -> no mechanism sentence; SUB3 keeps rep5 +0.0108 and the on-plane number as description only.
- Output: results/sub3/true_share_micro.md, label "screening".

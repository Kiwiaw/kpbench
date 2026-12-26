# Kill lines, 26 Dec 2026 engineer session (written and committed BEFORE any number of tonight)

Dispatch 2026-12-26 19:45. All arms: MICRO (393 flat queries, oldtown/P001 + hospital/P041), K100, RaCo candidates, LightGlue,
laptop GPU, branch past4-map, map settings `ret10` (retrieval top 10) AND `past4` (4 newest past keyframes).
Every number of tonight is labelled: MICRO, 2 flights, K100, screening, no verdict, one source until recounted.
Reference rows of 25 Dec (flat fails of 393, ret10 / past4): grid 123 / 187, sd 143 / 195, dpp0.5 92 / 169, random of top 200 189.0 / 243.3.

## MAIN, T99 step 2 (trimmed): cube0.5 in both settings + all-fail counts
- Arm: `cube0.5`. Flat fails, rep5, wall seconds per map setting.
- Counts from the saved rows (grid, sd, dpp0.5, cube0.5), per map setting: flat frames failed by all four rules, by dpp0.5 only,
  by grid only; of the 77 extra past4 dpp0.5 fails (169 - 92), how many grid also fails.
- KILL 1: two rules more than 10 frames apart flip order between ret10 and past4, or dpp0.5 is not lowest in a setting
  -> every claim is restricted to the tested map setting.
- KILL 2: under 85 of the 169 past4 dpp0.5 fails are failed by all four rules -> the rule-invariant floor is quoted for the old map only.
- Not done tonight: the GPU-h re-cost. Nothing queued.

## SUB4, T75: SSC as a second 2D spreading rule
- Arm: `ssc` = plain suppression via square covering (o = 1, pool = strongest 2000 with depth), the committed picker, no tuning.
- KILL A: SSC at or above sd in BOTH settings (>= 143 and >= 195) -> tier 1 is a grid-specific result, not "2D spreading helps".
- KILL B: SSC at or below dpp0.5 in EITHER setting (<= 92 or <= 169) -> the depth-aware margin over 2D spreading is gone; flag MAIN, SUB3.

## SUB3: does the dpp0.5 result depend on the scale of the quality term?
Fact fixed before the run (kpbench/pickers.py `pick_dpp`): the quality of dpp0.5 is already a function of the RANK only,
q_i = exp(-alpha * rank_i / 100), alpha = 1 (toy: rank 0 -> 1.00, rank 100 -> 0.37, rank 300 -> 0.05). The detector score value
never enters. So "raw" = the rank form, and the informative rank-preserving alternative is the score VALUE.
Transform list (all keep the order of the candidates; kernel sigma 0.5 m unchanged):
1. raw: `dpp0.5`, ret10 only, must reproduce 92 flat fails, else stop.
2. score value: q_i = s_i / max s (the detector score itself, floor 1e-6), `dppsv0.5` (tools/t99_micro_arms.py), ret10 AND past4.
3. flatter temperature: alpha = 0.5, `dpp0.5a0.5` (toy: rank 100 -> 0.61), ret10 AND past4.
The sharper temperature is dropped tonight (dispatch).
- KILL: dpp0.5 minus grid changes sign, or moves by more than 10 frames, under arm 2 or 3 in either setting
  (raw differences: ret10 -31, past4 -18) -> the board claim is tied to the raw quality scale; SUB4 prints it so.
- NOT a kill: a rescaled arm with rep5 above raw at flat fails within 10 frames in both settings = next SUB3 tune family.
- Caveat written now: 10 frames is inside MICRO noise (seed-to-seed spread of the 25 Dec arms was up to 10 frames), so a
  kill here is a flag for a DEV run, not a verdict.

## SUB1, T95: candidate 14 prereg addendum 2 + coverage in ret10 / past4
Addendum 2 (fixed before any value of the metric is opened; replaces the complete-case default of addendum 5 for the PRIMARY read):
- Primary read = ALL frames; a frame where the metric is undefined (no pose, fewer than 4 inliers with depth, or P <= 0) is scored as
  the WORST value of the metric (ranked below every defined frame; ties among undefined frames).
- Complete-case read (frames defined under all pickers of the comparison) = labelled sensitivity line.
- Flat frames are reported with both reads.
- A sign disagreement between the two reads on any pre-registered rule = NOT EVALUABLE for that rule.
Counts only tonight: defined / undefined per frame for grid, sd, dpp0.5, cube0.5 in ret10 and past4 x pose fail. No metric value.
- KILL: frames defined under all pickers < 90 % (< 354 of 393) in ret10 or past4 -> the held cand14 K100 item is not released in that setting.
- If the saved rows lack the inlier sets the metric needs: NOT EVALUABLE with the missing field name, no re-run; item stays held.

## SUB2, T97: independent recount (last in the session)
Independent script reading the per-frame rows (err_cm, rot_deg), not the summaries: fail = no pose or > 25 cm or > 2 deg.
Order: (1) T99 grid / sd / dpp0.5 115 / 134 / 90, 123 / 143 / 92, 187 / 195 / 169; (2) every past4 map = exactly 4 keyframes, all
before the query; (3) tonight's arms (raw must be 92 in ret10); (4) T80 filled depth 99.3 / 164.0, pixel DPP 125 / 177; (5) T75 random 189.0 / 243.3.
- KILL: a recount off by >= 1 frame -> that row is frozen and withheld from ed. 60.
- KILL: a past4 map with a keyframe at or after the query, or not exactly 4 -> every past4 number is frozen.
  Stated now: mapmodes.past_near returns FEWER than 4 for queries before the 5th keyframe (documented, "fewer near the start of a
  flight"); the check counts those queries and reports them; the freeze applies to a future keyframe or to more than 4, and to
  fewer than 4 when 4 earlier keyframes exist.

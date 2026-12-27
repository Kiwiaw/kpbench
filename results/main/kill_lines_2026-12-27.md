# Kill lines, 27 Dec 2026 engineer session (written and committed BEFORE any number of tonight)

Dispatch 2026-12-27 23:00. All arms: MICRO (393 flat queries, oldtown/P001 + hospital/P041), K100, RaCo candidates, LightGlue,
laptop GPU, branch past4-map. Every number of tonight is labelled: MICRO, 2 flights, K100, screening, no verdict, one source
until recounted. Differences under 10 frames are not read (seed noise).
Reference rows (flat fails of 393, ret10 / past4): grid 123 / 187, sd 143 / 195, dpp0.5 92 / 169, cube0.5 101 / 173, ssc 127 / 204.

## MAIN, T99 step 3: map-size arm past8
- Arms: `dpp0.5`, `grid`, `sd` with `--map past8` (the 8 newest keyframes before the query; toy: q = 97 -> 90, 80, ..., 20). Rows saved.
- Report: flat fails per rule, frames failed by all three, wall seconds per arm.
- Also, from the saved 26 Dec rows: of the 70 (ret10) / 136 (past4) frames failed by all four rules, how many have no pose and how
  many have a pose with error > 25 cm or > 2 deg.
- KILL 1: dpp0.5 past8 flat fails >= 155 (recovers under 14 of the 77 extra fails of past4) -> map size is not the lever; the
  map-size axis is closed and past4 stays the only second setting.
- KILL 2: two rules more than 10 frames apart flip order -> claims restricted per setting.
- VOID: a past8 map with a keyframe at or after the query -> arm void (checked under SUB2).

## SUB1, T95 step 3: candidate 15 counts
- Definition: results/sub1/cand15_prereg_2026-12-27.md (same commit as this file).
- Re-run `grid`, `sd`, `dpp0.5`, `cube0.5` in ret10 and past4 with `--save-picks --save-inliers` (new option of kpbench.evaluate,
  same fields as kpbench.run; files end in `_p`, the 26 Dec rows are not overwritten).
- Counts only, no metric value opened: candidate 15 defined / undefined per rule and setting, crossed with pose fail; exact
  candidate 14 coverage (pose found, at least 4 inliers with depth; the sign of the eigenvalue is counted, its value not printed).
- The 8 flat-fail counts must reproduce 123 / 143 / 92 / 101 and 187 / 195 / 169 / 173.
- KILL 1: candidate 15 defined under all four rules on < 354 of 393 frames in either setting, or more than 5 % of its undefined
  frames are pose fails -> candidate 15 dropped, tally 0/13, lane closes on TartanAir.
- KILL 2: exact candidate 14 coverage < 354 in either setting -> candidate 14 closed as circular (tally stays 0/12).
- FREEZE: a flat-fail count off by >= 1 frame -> rows frozen (SUB2), no count reported.

## SUB4, T75 step 2 (E4 of ed. 60): SSC with a capped pool
- Arms: `ssc1p300`, `ssc1p500` (the committed picker, pool = strongest 300 / 500 with depth, nothing else changed), ret10 and past4.
- Report: flat fails, rep5, mean pick rank, next to plain SSC 127 / 204.
- KILL B: a capped arm <= 102 (ret10) or <= 179 (past4), i.e. within 10 frames of dpp0.5 or below -> the depth-aware margin over
  2D spreading is not shown on MICRO; flag MAIN and SUB3; the board T75 control becomes mandatory before any depth-aware sentence.
- KILL A: both capped arms >= 143 AND >= 195 in both settings -> tier 1 is grid-specific.
- Neither -> the capped SSC with the fewer fails (sum of both settings) replaces plain SSC as the 2D comparator.

## SUB3, T100 step 2: score-power quality
Found while preparing step (a), before any arm: the laptop candidate caches (all six `*_raco.npz`) come from the earlier import
format and hold NO detector score, only the rank (`s = -rank`: 0, -1, -2, ...; kpbench/extract.py `import_pkl`).
- Consequence 1: the 26 Dec arm `dppsv0.5` ("quality = score value") divided rank by a maximum of 0; every quality hit the floor
  1e-6. It did not test the score value. That row and the sentence "the picker reads rank only, score value = sd exactly" are
  handed to SUB2 as VOID tonight.
- Consequence 2: step (a) needs true RaCo ranker scores. Tonight: `tools/t100_score_ratio.py` runs RaCo on the 393 MICRO query
  frames, checks that its keypoints are the cached ones in the cached order, and reports the per-frame ratio
  s(rank 100) / s(max) over candidates with depth (median, 10-90 %) and g with (median ratio)^g = 0.37.
- Rule if RaCo scores can be negative or the order check fails on > 5 % of frames: ratio NOT EVALUABLE, no arm.
- KILL (dispatch): median ratio > 0.9 -> no arm, quality-scale axis closed.
- Arms `(s / max s)^g` and `(s / max s)^(g/2)` need true scores on every query AND map frame (about 1500 frames). They run tonight
  only if the session has time after the other four lanes; otherwise next step. Pass line unchanged: rep5 >= 0.369 at flat
  fails <= 102 (ret10) AND <= 179 (past4); a pass is a flag for a DEV tune, never a verdict.

## SUB2, T97 (last)
- (1) `sd`, old map, rows saved: must recount to 134. Not 134 -> the 25 Dec old-map row (115 / 134 / 90) is frozen.
- (2) Independent script (json + gzip only, per-frame err_cm / rot_deg) recounts every arm of tonight; past8 maps: 0 keyframes at
  or after the query, never more than 8. PASS / FAIL per row in results/audit/session_2026-12-27.md.
- KILL: a recount off by >= 1 frame -> that row frozen, quoted by no lane.

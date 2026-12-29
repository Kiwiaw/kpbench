# Kill lines, 29 Dec 2026 engineer session (committed before any number of today)

MICRO = 393 flat queries (oldtown/P001 240 + hospital/P041 153), RaCo candidates, LightGlue, laptop GPU, both map settings
(ret10 = retrieval top 10, past4 = 4 most recent past keyframes), pose rule 2 deg / 25 cm. Two flights: screening only, no verdict.
A stored flat-fail count that does not reproduce exactly -> rows frozen (SUB2), nothing reported.
One script for the runs (tools/eng_2026-12-29.py), one independent recount (tools/t97_session_recount_2026-12-29.py, json + gzip only).

## SUB2, T97 objection 27: the all-rule fails at unlimited K (run first)
- Frames: the ret10 frames failed by all four rules (grid, sd, dpp0.5, cube0.5) at K100: 70 = 42 pose under every rule /
  2 no pose under every rule / 26 mixed. The groups must reproduce from the stored rows before the run. past4 (136 = 39 / 24 / 73)
  only if time.
- Unlimited K = no selection: every cached candidate of the frame (the cache holds the 2000 strongest per frame) on the query
  AND on every map keyframe, same retrieval, same matcher, same solver, seed 0. Coded as picker `sd` at K = 2000.
  Toy: frame with 2000 cached candidates -> 2000 picks (K100 rows: 100).
- Reported per group: frames that pass 2 deg / 25 cm; frames with >= 12 matches that fit the TRUE pose within 3 px
  (kpbench.evaluate.gt_consistent; K100: 5 of 42, 0 of 2, 0 of 26); median matches returned.
- KILL: more than 12 of 70 pass at unlimited K -> 'matching floor' is reworded as a K100 statement and MAIN's headroom
  number is reopened. 12 or fewer -> the floor stands and is printed with the unlimited-K count.

## MAIN, T75 objection 26: pool or rule
- Pool P = the P strongest candidates with depth (the definition inside ssc1p<P>). Code fact read before any run: grid already
  picks from a pool of 400 (pickers.pool_of: clip(4 K, 80, 400)); dpp0.5 picks from every candidate with depth; SSC default
  2000. So the stored grid 123 is a pool-400 number, not a full-pool number.
- Arms, K100, ret10 first, past4 if time: grid at P 300 / 400 / 500 / 2000 and dpp0.5 at P 300 / 500 (same rule, only the
  pool cut differs). Reproduction: grid P 400 = 123 (ret10) / 187 (past4); stored SSC 149 / 144 / 127 at P 300 / 500 / 2000
  (ret10), sd 143, dpp0.5 92.
- KILL (dispatch 22:20, governs): grid at pool 300 >= 143 fails of 393 -> pool is the lever, 'quota vs suppression' dropped
  for good. grid at pool 300 <= 127 -> the rule is the lever and SSC's rise is its own pool sensitivity. 128-142 ->
  'not separable on MICRO', no claim.
- Also printed, not deciding: paired counts grid vs SSC at the same pool (only-grid fails / only-SSC fails).

## MAIN, E1 trimmed (objection 24): solver re-seed on the 70 ret10 all-rule fails (after the pool arms)
- PnP seeds 1, 2, 3 (bench.PNP_SEED = order of the correspondences), all four rules, K100, ret10, the 70 frames only.
  Seed 0 on the same 70 frames must fail 70 of 70 under every rule (reproduction).
- A frame 'moves' when it passes under at least one rule at at least one of the 3 seeds.
- KILL: fewer than 5 of 70 move -> the all-fail headline stands as printed. 5 or more -> the headline is printed with the
  re-seed range.

## SUB4, E2 (objection 25): threshold sweep, stored rows only, no re-matching
- Rules dpp0.5, cube0.5, grid, ssc, sd; ret10 and past4; K100 rows already saved.
- Thresholds (rotation deg / position cm): 2/5, 1/10, 2/10, 1/25, 2/25 (audited), 2/50, 5/25, 5/50, 10/500. Fixed here.
- KILL: dpp0.5 < grid < sd (strict, flat fails of 393) breaks at any of the 9 thresholds in either setting -> ed. 62 prints
  the rule order as threshold-dependent. No break -> objection 25 answered (screening).

## SUB3: on-plane share of the picks, dpp0.5 vs cube0.5
- From the save-picks rows of 27 Dec (dpp0.5, cube0.5, grid, sd; ret10 and past4 files). On-plane share of a frame = picks with
  depth within 30 cm of the frame's dominant plane / picks with depth (bench.onplane, first field).
  Toy: 100 picks with depth, 82 within 30 cm of the plane -> 0.82.
- Per flat frame d = share(dpp0.5) - share(cube0.5); mean d and a 20-frame block bootstrap interval (10000 draws, seed 0).
  Query picks do not depend on the map setting, so ret10 and past4 must give the same number (check, not a second result).
- KILL: |mean d| < 0.01 -> mechanism claim dropped; rep5 +0.0108 stays the only SUB3 number.

## SUB2: session recount
- Every count reported today is recounted from the saved row files by the independent script. Tolerance 0 frames.
  One miss -> the row is frozen and not reported.

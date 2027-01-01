# Kill lines, 1 Jan 2027 engineer session (committed before any number of today)

MICRO = 393 flat queries (oldtown/P001 240 + hospital/P041 153), RaCo candidates, LightGlue, laptop, both map settings
(ret10 = retrieval top 10, past4 = 4 most recent past keyframes), pose rule 2 deg / 25 cm. Two flights: screening only, no verdict.
A stored count that does not reproduce exactly -> rows frozen (SUB2), nothing reported.
One script (tools/eng_2027-01-01.py), one independent recount (tools/recount_2027-01-01.py: own solver call, own truth test,
own pose error; nothing imported from kpbench.bench / kpbench.evaluate). Dispatch 1 Jan 11:45. Euler unreachable (no VPN).

Shared first step (`dump`): the all-rule fails at K100 (70 ret10 / 136 past4, groups 42 / 2 / 26 and 39 / 24 / 73 must
reproduce) are matched again with every cached candidate, exactly as on 30 Dec, and the matches (map point, query pixel,
confidence) are stored per frame. Freeze: per frame the match count, the true-match count and the true / false string by
confidence must equal the 30 Dec file (results/eval/micro/outlier_probe_<map>.json.gz).

## MAIN, objection 34: the solver stopped too early (2 million draws)
- Frames: the 28 (ret10) / 31 (past4) all-rule fails that hold >= 12 true matches at unlimited budget.
- Arm: the same solver as bench.pnp (AP3P RANSAC, 3 px, confidence 0.9999, LM refinement on the inliers, seed 0) with the draw
  limit raised from 2000 to 2 000 000, on ALL matches of the frame (no filter). Pass = 2 deg / 25 cm.
  Toy: 1700 matches, 24 true = 1.4 %; a 3-point draw is all-true with probability 0.014^3 = 2.7e-6, so about 1.7 million
  draws are needed for a 99 % chance of one all-true draw; 2000 draws give 0.5 %.
- Freeze: with 2000 draws the passes on these frames must equal the stored ones (4 of 70 / 6 of 136 over all frames).
- Printed with it: draws actually used cannot be read from OpenCV, so per frame the true share and the draws needed for 99 %
  (log 0.01 / log(1 - share^3)) are printed, and the pass count split at "needed <= 2 million".
- KILL: fewer than 14 of 28 (ret10) pass, and fewer than 16 of 31 (past4) -> "more draws" is not the remedy, the floor wording
  ("correct matches drowned, not recovered by the standard solver at any practical draw count") stays.
  Half or more pass in a setting -> the floor wording drops "unsolved" for these frames in that setting: they are solver-budget
  fails; re-dispatch (SUB4 objection 34 answered against us, MAIN: draw budget as an axis, with its time cost printed).
- Added before the run (code reading): OpenCV draws 4 points per hypothesis for AP3P (3 + 1 to pick the root), so the all-true
  chance is share^4, not share^3: at 1.4 % about 120 million draws for 99 %. Both 'draws needed' columns are printed; the kill
  rule (pass counts) is unchanged.
- ret10 first; its counts are committed before past4 runs. Time per frame printed (2 million draws is not a real-time setting).

## SUB1: true-match share as a candidate metric (the dispatch's "candidate 14"; 14th candidate of the tally, file name cand16)
- Definition: per frame and rule, S = true matches / returned matches at K100 (true = map point within 3 px of the matched
  pixel under the TRUE pose, evaluate.gt_consistent; stored `_pg` rows of 28 / 30 Dec). No matches -> S = 0 (worst).
  Toy: 67 matches, 39 true -> S = 0.58.
- Already opened on 30 Dec (so NOT part of today's test): dpp0.5 - cube0.5 +0.042 [+0.020,+0.063] ret10, +0.029 past4;
  dpp0.5 - grid +0.076 / +0.045 (20-frame blocks). These intervals exist; what has no interval is the SUB1 contrast
  uniform rule minus score ranking (grid - sd, dpp0.5 - sd), unopened until now.
- Rules 1-3 of the 11 Dec prereg as used for candidate 15 (tools/sub1_cand15_read.py), value = S (raw, no log: S = 0 occurs):
  rule 1: flat fail ~ log(1 + n_inl) with and without S, leave-one-flight-out, pooled over the two rules of a contrast:
          dAUROC >= +0.01 and flight-bootstrap lower bound > 0;
  rule 2: d = S(uniform) - S(sd) per frame, 20-frame block bootstrap z >= 2.5; the 95 % block interval is printed;
  rule 3: frames where exactly one of the two fails: the passing side has the higher S in >= 70 %, sign test p < 0.05.
  Holm over the 2 contrasts of a setting; both settings must pass with the same signs.
- KILL (dispatch): the 20-frame block interval of dpp0.5 - sd in ret10 covers 0 -> no guard, closed.
  KILL (tally): any of rules 1-3 fails in any cell -> tally 0 of 14, TartanAir line stays closed.
- Known weakness, stated before the read: S needs the true pose and is close to the inlier count by construction; rule 1 is the
  test of whether it says anything the inlier count does not.

## SUB2, objections 29 / 33: second-source recount
- Independent script from the stored match dump: own cv2 call, own 3 px truth test, own camera-centre / rotation error.
- Recounted per frame against results/eval/micro/outlier_probe_<map>.json.gz (30 Dec): true-match count (42 of 70 / 105 of 136
  below 12), pass with all matches (4 / 6), pass with only the true matches (25 of 28 / 28 of 31), pass with the 50 / 100 / 200
  most confident matches under seeds 1-3 (cells 3 of 70 / 7 of 136).
- Agreement = share of per-frame verdicts equal to the stored ones, per quantity and setting.
- KILL: agreement under 95 % in any quantity, or any headline count (42 / 105, 25 / 28, 3 / 7) off by 1 or more -> SUB2 FAIL,
  the 30 Dec numbers are frozen and leave the positioning text.
- Limit stated now: matches come from the same matcher call on the same GPU; the recount covers truth test, solver call and
  counting, not LightGlue itself.

## SUB3, objection 35: are the match-starved frames simply not covisible with their map?
- Frames: the all-rule fails with fewer than 12 true matches at unlimited budget: 42 (ret10) / 105 (past4).
- Covisibility of a query with its map (ground-truth poses and depth maps, no matcher): the query's candidates with depth are
  lifted to 3D and projected into each map keyframe; a candidate is visible there if it lands inside the image and the
  keyframe's depth at that pixel agrees with its projected depth within 5 % (else occluded).
  C = share of the query's candidates visible in at least one map keyframe. Toy: 1900 candidates with depth, 380 visible -> C = 0.20.
- "Lacks covisibility" = C < 0.10 (the lower overlap bound of the usual matchable-pair protocols). Also printed: the count at
  C < 0.05 and C < 0.30, the best single keyframe, median C of starved frames vs the frames that pass under dpp0.5.
- KILL: more than half of the 42 (ret10: 22 or more) or of the 105 (past4: 53 or more) lack covisibility -> in that setting
  "starved" is a retrieval / map problem, those frames leave the 70 / 136 denominator of the selection floor (re-dispatch MAIN).
  Otherwise: starved frames see the map and still get no correct matches = matching limit stands.
- Not covered: scale and viewing-angle change between query and map (printed as description if cheap: median depth ratio).

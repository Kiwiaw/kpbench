# Kill lines, 28 Dec 2026 engineer session (committed before any number of today)

MICRO = 393 flat queries (oldtown/P001 + hospital/P041), K100, RaCo candidates, LightGlue, laptop GPU, both map settings
(ret10 = retrieval top 10, past4 = 4 most recent past keyframes). Two flights: screening only, no verdict.
A flat-fail count off by >= 1 frame from the stored one -> rows frozen (SUB2), nothing reported.

## MAIN, T99 step 4 (links T27): what the rule-invariant fails are made of
- New option `kpbench.evaluate --save-gt` (needs --save-picks --save-inliers): per query the picks whose match agrees with the
  TRUE pose = map point projected with the true pose within 3 px of the matched pixel (3 px = the RANSAC inlier threshold of
  bench.pnp) and in front of the camera. Toy: 40 matches, 15 within 3 px under the true pose -> 15.
- Runs: dpp0.5 and grid, ret10 and past4 (4 runs). Counts must reproduce 92 / 123 and 169 / 187.
- A frame is "solvable" if it has >= 12 such matches under dpp0.5. Reported for the all-four-fail groups of 27 Dec:
  ret10 70 = 42 pose under every rule / 2 no pose / 26 mixed; past4 136 = 39 / 24 / 73.
- KILL: fewer than 11 of the 42 ret10 frames solvable -> the floor is a matching floor, T27 closed as a MAIN route, diagnosis
  sentence = "wrong matches". 21 or more of 42 solvable -> the T27 planar-aware solver arm is the next MAIN laptop step.
  Between 11 and 20: neither, reported as mixed.

## SUB1, T95: the single value read of candidate 15 (look 13)
- Definition unchanged: results/sub1/cand15_prereg_2026-12-27.md. Predictor = P2 only (lambda_min / picks with depth), on the
  8 save-picks rows of 27 Dec. No pose frames stay in (n_inl = 0); 0 undefined frames, so addendum 2 has nothing to fill.
- Contrasts: grid vs sd and dpp0.5 vs sd, each in ret10 and in past4. Rules 1-3 as coded in tools/sub1_cand14_score.py:
  1 pooled over the two rules of a contrast, leave-one-flight-out logistic of flat fail on log(1 + n_inl) with and without
    log(P2): dAUROC >= 0.01 and flight-bootstrap one-sided lower bound > 0;
  2 d = P2(uniform) - P2(sd) per frame, 20-frame block bootstrap z >= 2.5;
  3 frames where exactly one of the two fails: the passing side has the higher P2 in >= 70 %, sign test p < 0.05.
  Holm over the 2 contrasts inside a setting (alpha 0.025 for rules 1, 2; 0.05 for rule 3).
- Also printed (not deciding): median P2 on pass vs fail frames per rule and setting, within-rule dAUROC of rule 1.
- KILL: candidate 15 fails any of rules 1-3 in either map setting, or the sign of a rule-1 dAUROC or rule-2 mean differs
  between ret10 and past4 -> tally 0/13, TartanAir line closed, no K400 run. A pass = screening flag, then the K400 leg
  (grid, sd, dpp0.5, cube0.5, both settings; K400 sign opposite to K100 in either setting -> same kill).

## SUB3, T100 step 3: score-power quality
- Pre-registration: results/sub3/score_power_prereg_2026-12-28.md (same commit).

## SUB2, T97: session recount
- Every count reported today is recounted from the saved row files by an independent script (json + gzip only).
  Tolerance 0 frames. One miss -> the row is frozen and not reported.

# Kill lines, 1 Jan 2027 engineer session, second round (committed before any number of this round)

MICRO = 393 flat queries (oldtown/P001 240 + hospital/P041 153), RaCo candidates, LightGlue, laptop, both map settings
(ret10 = retrieval top 10, past4 = 4 most recent past keyframes), pose rule 2 deg / 25 cm. Two flights: screening only, no verdict.
A stored count that does not reproduce exactly -> rows frozen (SUB2), nothing reported.
Script tools/eng_2027-01-01b.py, independent recount tools/recount_2027-01-01b.py. Dispatch 1 Jan 13:10. Euler unreachable (no VPN).
Inputs: the match dump of this morning (cache/match_dump_<map>.npz, freeze-checked against the 30 Dec file) and the stored rows.

## MAIN, objection 32 step 1: is the true pose among the top 5 pose modes of the solver?
- Frames: the all-rule fails with >= 12 true matches that still fail at 2 000 000 draws: 24 (ret10) / 24 (past4), of which the
  wrong pose out-votes the true set on 24 / 23 (results/main/draws2m_micro_<map>_2027-01-01.json). The kill is counted on the
  24 / 23 out-voted frames; the 24th past4 frame is printed next to them.
- Arm: own hypothesis loop on ALL matches of the frame, same model as bench.pnp: 2000 draws of 4 matches (numpy default_rng(0)),
  AP3P on each draw (cv2.solvePnP, SOLVEPNP_AP3P), inliers = matches within 3 px. Modes: hypotheses sorted by inlier count;
  mode 1 = the best; the next mode = the best remaining hypothesis whose camera centre is more than 25 cm from every kept
  mode; 5 modes kept. Each mode is refined by LM on its inliers (as bench.pnp) and scored with the 2 deg / 25 cm rule.
  Toy: 500 matches; hypotheses with 98, 97, 60, 19 inliers; the 97 one stands 3 cm from the 98 one -> modes are 98, 60, 19.
- Freeze: mode 1 must fail on every one of these frames (they fail under the OpenCV solver at 2000 and at 2 million draws);
  a frame where mode 1 passes is printed and kept in the count (own loop, other random draws), more than 2 such frames in a
  setting -> the loop does not reproduce the solver, nothing reported.
- KILL: a mode among the top 5 meets the rule on fewer than 12 of 24 (ret10) and fewer than 12 of 23 (past4) -> the true pose
  is not among the solver's leading modes, "pick among the modes" (step 2) is not run.
  Half or more in a setting -> step 2 (a realisable rule to pick among the 5 modes) is worth a ticket in that setting.
- Printed with it (descriptive, no kill): rank of the passing mode, its inlier count against mode 1, and the number of the
  2000 draws that were all-true. Known before the run: at a true share of about 10 % a 4-match draw is all-true with
  probability 1e-4, so 2000 draws hold about 0.2 all-true draws per frame. To separate "true pose never drawn" from "drawn but
  outside the top 5", the same loop is repeated with 200 000 draws (about 20 all-true draws) and the same mode rule; that
  column is descriptive and does not change the kill, which is counted at 2000 draws as dispatched.
- ret10 first; its counts are committed before past4 runs.

## SUB1: shifted-pose rate (15th candidate of the tally, file name cand17)
- Definition: per frame and rule at K100, V = 1 if the returned pose has rotation error <= 2 deg and position error > 25 cm,
  else 0 (no pose -> 0). Shifted-pose rate = mean V over the 393 flat queries. Lower is better.
  Toy: 393 queries, 40 with the camera turned right but standing 3 m off -> rate 10.2 %.
- Stored `_pg` rows (err_cm, rot_deg); flat fails must reproduce 123 / 143 / 92 / 101 (ret10) and 187 / 195 / 169 / 173 (past4)
  for grid / sd / dpp0.5 / cube0.5.
- Rules 1-3 exactly as for candidate 14 this morning (tools/eng_2027-01-01.py cand16), value = 1 - V (so "higher = better"
  keeps every sign): rule 1 dAUROC of flat fail ~ log(1 + n_inl) with and without the value, leave-one-flight-out, pooled over
  the two rules of a contrast, >= +0.01 and flight-bootstrap lower bound > 0; rule 2 d = V(sd) - V(uniform) per frame,
  20-frame block z >= 2.5, 95 % block interval printed; rule 3 frames where exactly one of the two rules fails: the passing
  side has the lower V in >= 70 % of the untied frames, sign test p < 0.05. Holm over the 2 contrasts (grid - sd, dpp0.5 - sd)
  of a setting; 12 cells = 3 rules x 2 contrasts x 2 settings.
- KILL (dispatch + tally): any of the 12 cells fails, or a rule-2 block interval covers 0 -> tally 0 of 15, lane stays
  diagnostic until Euler is back.
- Known weakness, stated before the read: V = 1 implies a fail by definition, so rules 1 and 3 are close to automatic (a
  passing frame always has V = 0). Rule 2 is the only cell that can say whether uniform rules lower the shifted-pose rate.
  Printed next to it: shifted share of each rule's fails, and the rate of the other fail kinds (no pose, rotation off).

## SUB2: second-source recount of this morning's single-script numbers
- Independent script (numpy + cv2, own projection, own truth test, own solver call, own bootstrap; nothing from
  kpbench.bench / kpbench.evaluate / kpbench.stats / the session scripts; poses, depth maps and candidates are read through
  the kpbench loaders, which is the stated limit, as is the LightGlue call behind the match dump).
- T103 medians on the frames failing at 2 million draws: inliers of the returned pose vs true matches 426.5 vs 70.5 (ret10) /
  456 vs 41 (past4), rotation right (<= 2 deg) 21 / 18, median true share over the 28 / 31 frames 9.5 % / 11.2 %.
- T104: S = true matches / returned matches from the stored `_pg` rows; dpp0.5 - sd ret10 mean difference +0.055 with its
  20-frame block interval [+0.017, +0.091] (own bootstrap, other random numbers: ends within 0.005), the other three contrasts
  likewise, rule 2 z and rule 3 counts, rule 1 dAUROC (own logistic fit, within 0.01) and the sign of its lower bound; the
  failing cells must be the same 5 of 12.
- T106: covisibility C per flat query recomputed; starved frames lacking (C < 0.10) 0 of 42 / 25 of 105, past4 under 0.30: 47,
  medians 0.91 (ret10 starved), 0.33 (past4 starved), 0.86 (past4 passing). Per-frame agreement = the C < 0.10 verdict equal
  and |C - stored C| <= 0.01.
- KILL: any headline count differs, a median or interval end outside its tolerance (medians 0.005 on C and shares, exact on
  inlier medians), or per-frame agreement under 95 % in any quantity -> SUB2 FAIL, that number is frozen and leaves ed. 65.

## SUB3: is detector repeatability lower on the match-starved frames?
- Definition (named repeat5px here; it is NOT the stored rep5 column, which compares picks across time lags): for a flat
  query, best map keyframe = the map keyframe in which most of the query's candidates are visible (true poses, depth maps,
  5 % depth agreement, as in this morning's covisibility). repeat5px = share of those visible candidates whose reprojection
  into that keyframe has one of the keyframe's cached candidates (with depth, the set the matcher sees) within 5 px.
  All cached query candidates (up to 2000), no selection. Frames with fewer than 20 visible candidates are left out and counted.
  Toy: 2000 candidates, 1500 visible in the best keyframe, 600 of them land within 5 px of a keyframe candidate -> 0.40.
- Groups: ret10 the 42 starved frames (all-rule fails with < 12 true matches) vs the frames that pass under dpp0.5 (301);
  past4 the 80 starved frames with covisibility C >= 0.10 vs the passing frames (224). Group sizes must reproduce.
- Statistic: mean repeat5px starved minus passing, 95 % interval from a 20-frame block bootstrap (blocks resampled, both group
  means recomputed). Printed: the same difference inside each half of the split at distance ratio 1.19 (median depth of the
  shared points in the keyframe / in the query; ratio > 1.19 = keyframe farther), medians, and the chance level (share of
  random reprojection positions that land within 5 px of a keyframe candidate) so that density is not read as repeatability.
- KILL: the interval of starved minus passing covers 0 or lies above it in ret10 -> repeat5px is not lower on starved frames,
  starvation is matcher-side, no repeatability lever. Interval below 0 -> detector repeatability under scale change is a
  candidate cause (description only; two flights).
- ret10 first, then past4.

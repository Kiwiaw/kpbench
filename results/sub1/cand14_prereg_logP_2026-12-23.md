# SUB1 candidate 14: prereg addendum 3, log(P) in rule 1 (engineer 2026-12-23, dispatch 21:35 SUB1, T95)
Written before any real row exists (0 of the 6 row ids of euler/fetch_cand14.sh) and before any real predictor value, AUROC or contrast was looked at.
Adds to cand14_realrow_prereg_2026-12-19.md and cand14_bins_addendum_2026-12-20.md; changes nothing else.

**Addendum (approved by the 23 Dec 00:10 and 21:35 dispatches): rule 1 logistic uses log(P); frames with P <= 0 or no pose are dropped and counted;
no raw-P variant.**

- Rule 1 = leave-one-flight-out logistic of fail on log(1 + n_inl), with and without log(P), for P1 (lambda_min), P2 (lambda_min / n_inl),
  P3 (lambda_min / lambda_max). Toy: P = 0.001, 0.1, 10 enter as -6.9, -2.3, +2.3; the raw values would let the one large frame set the slope.
- P <= 0 (or not finite) has no logarithm: the frame is dropped from every rule, for all predictors and for rep5 alike, and counted as `p_le0`
  next to `no_pose`, per read. Before today the scorer clamped such a value to 1e-300 instead of dropping it; changed in tools/sub1_cand14_score.py
  load() in the same commit as this text (lambda_min <= 0 makes P1, P2 and P3 non-positive together, so one test covers the three).
- No raw-P variant is scored, reported or kept as a fallback. Rules 4 and 5 use AUROC, which is rank-based, so the log changes nothing there.
- Nothing may change after the fetch: the scorer file hash at the first read must equal the hash recorded below, or the read is void.

KILL (dispatch): with log(P) the count-only null passes any predictor, or the planted effect fails -> scorer bug, the read stays blocked.

## Done after the addendum commit (458f49bb), no real predictor value, AUROC or contrast looked at
- Scorer hash recorded: tools/sub1_cand14_score.py git blob 0b7d7790d6ea2f45a747b541b6275b42ba0cf66f (commit 458f49bb),
  sha256 of the working file 489b2494bb1cb208f1fd5a7713a1a8f4a4447b76ac4b8751723adf0270af0d51. The read is void if the blob differs.
- Self-test rerun unchanged (`--selftest`, 3 x 5580 synthetic rows): **PASS**. Planted effect passes rules 1-5 for P1, P2, P3; pure null passes no
  rule; count-only null passes no predictor (rule 5 alone passes for P1, rules 1-4 reject it). Same as 22 Dec; kill not met.
- Schema smoke of the held item's exact command (`kpbench.run ... --save-picks --save-inliers --tag inl`, dpp0.5 / grid / sd, hospital/P041, K100,
  LightGlue, scratch results folder, nothing written to results/runs): run ids raco_<arm>_K100_same_lg_inl = the 3 K100 ids of euler/fetch_cand14.sh;
  file keys device / flight / onplane / picks / rows; 530 rows and 530 pick lists per arm; on the first 5 frames every onplane entry has 6 fields,
  100 picks of 2 numbers, 100 pick depths, field 6 a list of inlier indices or null (no pose); meta has_picks and has_inliers true.
  Scorer `--smoke --micro` on these rows: 459 flat, 39 no pose (dpp0.5 5, grid 13, sd 21 of 153), 0 missing fields, 0 with < 4 inliers,
  0 with P <= 0, 420 scored; rules 1-4 computed on real row pairs for the first time (18 cells, all boolean; values not printed);
  all / bin 1 / bin 2 sets finite. Size 1.2 MB for 3 arms x 1 flight.
- Cost: K100 leg 8.3 GPU-h (held Qx-sub1-cand14-k100), K400 leg 20.7 GPU-h [P] = 6.9 per arm x 3 (held Qx-sub1-cand14-k400, sized 20 Dec); 29.0 together.
- MegaDepth: "save per-pair inlier counts and inlier points" is in the new held control item (keypoint-gap-agent queue/_held/Qx-md1500-sd-control.json).

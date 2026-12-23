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

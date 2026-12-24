# Candidate 14: test-retest of log(P) under the PnP seed (engineer 2026-12-24, dispatch 17:20 SUB1, T95)
Prereg addendum 4, committed before the run. No outcome is read: no value of P, and no relation of P to pose failure, is printed or opened.

## Rule (written before any number)
Why: since kpbench b60c39f4 the PnP seed = order of the correspondences; 6 of 530 verdicts flip per seed (grid, hospital/P041), so the inlier
set behind P (pose-Hessian min eigenvalue of the rotation-marginalised centre block, tools/sub1_cand14_score.py `schur`) depends on the seed.
Run: grid, hospital/P041, 530 queries, K100, LightGlue, same map, --save-picks --save-inliers, seeds 0, 1, 2 (scratch results folder).
Compute log(P) per frame exactly as the scorer does (all queries of the flight, frames dropped by the scorer's own rules: no pose, < 4
inliers with depth, P <= 0). Print ONLY: the number of frames scored in all three seeds, and the Spearman correlation of log(P) between
seeds (3 pairs), for P1 (raw), P2 (per inlier) and P3 (ratio to the largest eigenvalue). Rule is read on P2, the registered predictor form
"per inlier"; P1 and P3 are printed for information.

KILL: Spearman < 0.8 on any of the 3 pairs -> one-seed P is too noisy: addendum "P = median over seeds 0-2" committed before any real row,
K100 re-costed to 3 x 8.3 = 24.9 GPU-h [P] and moved behind T80 A. All pairs >= 0.8 -> the read stays seed 0, nothing changes.

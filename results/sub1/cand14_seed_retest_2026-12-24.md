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

## Result (tools/seed_retest.py; grid, hospital/P041, 530 queries, K100, LightGlue, seeds 0 / 1 / 2, scratch results folder, laptop)
Printed: frame counts and Spearman only. No value of P and no relation of P to pose failure was printed or opened.

| | frames scored per seed (0 / 1 / 2) | scored in all three | Spearman 0-1 | 0-2 | 1-2 |
|---|---|---|---|---|---|
| P2 = log(min eigenvalue per inlier), all 530 queries (**the rule**) | 513 / 509 / 512 | 507 | **0.924** | **0.940** | **0.932** |
| P1 = log(min eigenvalue), all | | 507 | 0.945 | 0.959 | 0.952 |
| P3 = log(min / max eigenvalue), all | | 507 | 0.945 | 0.949 | 0.940 |
| P2, flat queries only (153 flat, as the scorer reads) | | 134 | 0.927 | 0.936 | 0.938 |
| P1, flat only | | 134 | 0.972 | 0.975 | 0.971 |
| P3, flat only | | 134 | 0.895 | 0.945 | 0.927 |

- **Kill check: lowest P2 pair 0.924 >= 0.8 -> NOT MET. The read stays seed 0, nothing changes** (K100 8.3 GPU-h [P], no 3-seed median).
- Lowest value of the table: P3 flat 0.895 (information only, n 134).
- Limits: one flight, one picker (grid); the scorer's flat subset has 134 frames. The frames scored differ by seed (513 / 509 / 512; 507
  common): 6 frames per seed change pose / no-pose or drop below 4 inliers with depth, so the no-pose drop rate of the read is itself
  seed-dependent at about 1 % of frames; the scorer already counts drops per run id.
- Held items: Qx-sub1-cand14-k400 "released only after the K100 read passes rules 1-4"; both cand14 items "requires kpbench >= b60c39f4, seed 0".

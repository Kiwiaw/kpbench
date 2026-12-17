# SUB1 candidate 14 dry-run on MICRO caches (engineer 2026-12-17, laptop, Euler unreachable)
Schema and coverage only. No B value, picker contrast or AUROC computed or printed (prereg frozen, tally 0/12).
Prereg: keypoint-gap-agent results/sub1/REPORT_sub1_close.md, addenda 2026-12-11 + 2026-12-16 (B_raw, B_inl).

## Main finding: no real-row scorer existed
- Held item Qx-sub1-cand14-k100 only writes rows (euler/run.sbatch PICKS=1 INLIERS=1 -> kpbench.run --save-picks --save-inliers).
- euler/sub1.sbatch / sub1_score.sbatch call kpbench.evaluate, kpbench.sub1, sub1_ferranti, sub1_prereg: none reads the 6th onplane field or computes J^T J.
- Only B code before today: keypoint-gap-agent tools/sub1_ab_selftest.py metric_b (synthetic scenes, no row reader).
- Added tools/sub1_cand14_dryrun.py (py_compile OK): row reader + metric_b on rows, prints coverage counts only. It is NOT the rule 1-4 scorer.

## Code path (rows -> B)
- Row file results/runs/<run>/<flight>.json.gz: picks[q] = [[u, v]] (0.1 px); onplane[q][4] = per-pick depth (0.01 m, None = sky); onplane[q][5] = PnP inliers as pick indices (None = no pose).
- X = to3d(u, v, depth) of the inlier picks (query camera frame); J, Schur centre block S, B_raw = lambda_min(S), B_inl = B_raw / len(inliers).

## Coverage
| rows | queries | finite B_raw and B_inl | no pose (B = 0 by rule) | no field | < 4 inliers with depth | non-finite |
|---|---|---|---|---|---|---|
| dump hospital/P041 dpp0.5 K100 lg, all queries | 530 | 524 | 6 | 0 | 0 | 0 |
| same, MICRO queries | 153 | 149 | 4 | 0 | 0 | 0 |
| local board raco_{dpp0.5,grid,sd}_K100_same_lg | 3 x 18571 | not computable | (n_inl < 4: 60 / 94 / 110) | 18571 each | - | - |

- Dump: len(inliers) = row n_inl on 524/524; no inlier lacked depth. Synthetic edge rows (missing field, None inliers, 3 inliers, depth None) take the right branch.
- Placeholder poses (as t73_r2_smoke): fail rate 69.6 % is meaningless; the dump tests schema and code path only.
- Real-row no-pose share from board n_inl: 264 / 55713 = 0.47 % (all n_inl < 4; none 4-5).

## Kill (> 5 % of rows cannot produce B_inl)
NOT MET: 0 / 530 dump queries cannot produce B (no-pose queries get B = 0 by the prereg rule). Board rows lack picks/inliers (100 %), as already known: they need the held run.

## Flags for the read (not decided here)
1. Rows do not store the estimated pose; prereg says "at the estimated pose". Tool uses the true pose (query depth). Choose: accept, or have run.py store R, t (then rows need regenerating).
2. 11 + 16 Dec text says lambda_min(H) (full 6x6, mixes rad and m). Self-test and this tool use the Schur centre block. Pin which one before the read.
3. Picks are rounded to 0.1 px and depths to 0.01 m before storage; B uses the rounded values.

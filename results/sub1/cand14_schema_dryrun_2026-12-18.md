# SUB1 candidate 14: end-to-end schema dry run (engineer 2026-12-18, laptop, Euler unreachable)
Schema, coverage and size only. No B value, no picker contrast, no AUROC (prereg frozen, tally 0/12). MICRO is not a prereg split.

## What ran
- `python -m kpbench.run --det raco --picker {dpp0.5,grid,sd} --K 100 --map same --matcher lg --flights hospital/P041 --save-picks --save-inliers --tag c14dry`
  = the held item's path (euler/run.sbatch PICKS=1 INLIERS=1), real LightGlue + PnP poses (not the placeholder poses of the 17 Dec dry run).
- Output to a scratch KPBENCH_RESULTS dir (nothing written under results/runs). 50-93 s per picker on the laptop GPU.
- Coverage: `python tools/sub1_cand14_dryrun.py --res <scratch> [--micro] <3 run ids>`.

## Coverage
| picker | MICRO queries | finite B_raw/B_inl | no pose (B = 0 by prereg rule) | cannot compute | all 530 queries: finite / no pose |
|---|---|---|---|---|---|
| dpp0.5 | 153 | 148 | 5 | 0 | 523 / 7 |
| grid | 153 | 140 | 13 | 0 | 513 / 17 |
| sd | 153 | 132 | 21 | 0 | 505 / 25 |
| total | 459 | 420 (91.5 %) | 39 | **0** | 1541 / 49 |

- Fields: rows + picks + onplane (per-pick depth, PnP inlier indices) present in every query; len(inliers) = row n_inl on all queries; 0 inliers without depth.
- File also carries a top-level `flight` key (row column 0 is still 0, see results/audit/t92_recompute_2026-12-18.md).

## Against the dispatch kill (">= 170 of 180 finite")
- Data path: **PASS**: 0 of 459 queries cannot produce B; every non-finite case is a PnP failure, which the prereg scores as B = 0 (stays in).
- Strict reading (finite eigenvalue only): 420 / 459 = 91.5 % < 170 / 180 = 94.4 %. The shortfall is real pose failures (sd 21 / 153), not a missing field. Flagged for the next dispatch to decide which reading applies; no change to the held item.

## Size (matters: Euler home 43.64 of 45 GB)
- 0.38-0.39 MB per flight of 530 queries = ~0.72 KB per query with picks + inliers.
- Board scale 18571 queries x 3 pickers = **~40 MB** [P, linear scaling], vs ~12 MB written in queue/_held/Qx-sub1-cand14-k100.json (3.4x low). Still far below the 2.5 GB to be freed.

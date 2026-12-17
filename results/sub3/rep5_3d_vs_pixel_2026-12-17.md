# rep5: dpp0.5 (3D) vs dpp2d120a1 (pixel) on the +2.75 gate rows (SUB3, 2026-12-17)

Rows: results/runs/raco_dpp0.5_K100_same_lg_g-dpp2d120a1-fresh and results/runs/raco_dpp2d120a1_K100_same_lg_g-dpp2d120a1-fresh
(FRESH-1, K100, LightGlue, 14 flights, 13440 rows per arm; see results/audit/rows_check_dpp2d_2026-12-16.md). Laptop, no Euler.
Tool: tools/rep5_3d_vs_pixel.py. All numbers [P] (single method; SUB2 audits later).

## Read rule (written and saved before any difference was computed)

- Step 1 check: rows must carry a rep5 column (meta cols) with a non-NaN share reported per arm; if absent -> NOT EVALUABLE, stop.
- Endpoint: paired rep5, dpp0.5 minus dpp2d120a1, same query in both arms; rows where either arm's rep5 is None/NaN dropped pairwise.
- Subsets: flat frames = results/labels/<flight>.json plane_frac >= 0.85 (kpbench.splits.FLAT, the gate's flat bin); and all frames.
- CI: paired flight-block bootstrap = kpbench.stats.paired_diff (read-only import) on the per-query differences, blocks = 20
  consecutive frames of a flight (kpbench.stats.block_ids, the gate's blocks), seed 0, 10 000 resamples, 95 % percentile interval.
  (paired_diff reports x100; divided back to rep5 units.)
- Flight sign test: per flight, mean paired rep5 dpp0.5 vs dpp2d120a1 on the subset; better / worse / tie; two-sided binomial p
  on better + worse (ties dropped) = min(1, 2 x one-sided kpbench.stats.sign_test of the larger side).
- PASS (rep5 edge for dpp0.5) = CI lower bound > 0 AND >= 10 of 14 flights favour dpp0.5; evaluated for flat (primary) and all.
  Else: 'no rep5 edge'.
- Flights with 0 flat frames are listed and count as not favouring dpp0.5 in the flat 10-of-14 count.
- Context only, not rule: DEV tune hint rep5 0.4519 (dpp0.5) vs 0.3755 (dpp2d120a1); fail gap +2.75 [+1.08, +4.90] pts
  (dpp2d120a1 minus dpp0.5, flat) on these rows.

## Results
### Step 1: rep5 column

- raco_dpp0.5_K100_same_lg_g-dpp2d120a1-fresh: rep5 in cols = True, rows 13440, non-NaN 13377 (99.53 %) [P]
- raco_dpp2d120a1_K100_same_lg_g-dpp2d120a1-fresh: rep5 in cols = True, rows 13440, non-NaN 13377 (99.53 %) [P]

### Step 2-3: paired rep5 dpp0.5 - dpp2d120a1 [P]

#### flat (n paired = 2063)

| flight | n | rep5 dpp0.5 | rep5 dpp2d120a1 | diff |
|---|---|---|---|---|
| factory_easy/P005 | 186 | 0.2970 | 0.3070 | -0.0099 |
| factory_hard/P009 | 177 | 0.3556 | 0.3158 | +0.0398 |
| factory_hard/P010 | 20 | 0.2505 | 0.2240 | +0.0265 |
| factory_hard/P011 | 99 | 0.3925 | 0.3964 | -0.0038 |
| hospital_easy/P004 | 124 | 0.4260 | 0.3912 | +0.0348 |
| hospital_easy/P006 | 233 | 0.5524 | 0.4841 | +0.0683 |
| hospital_easy/P019 | 111 | 0.5679 | 0.5429 | +0.0250 |
| hospital_easy/P025 | 217 | 0.5845 | 0.4595 | +0.1249 |
| oldtown_easy/P000 | 121 | 0.7670 | 0.6432 | +0.1238 |
| oldtown_easy/P001 | 338 | 0.6596 | 0.5307 | +0.1289 |
| oldtown_easy/P002 | 297 | 0.5776 | 0.4289 | +0.1487 |
| oldtown_easy/P004 | 0 | - | - | - |
| oldtown_easy/P005 | 60 | 0.7317 | 0.6093 | +0.1223 |
| oldtown_easy/P007 | 80 | 0.7379 | 0.6581 | +0.0798 |

- means: dpp0.5 0.5447, dpp2d120a1 0.4614 [P]
- diff +0.0833 [+0.0696, +0.0984] (95 % block CI, 20-frame blocks, seed 0, 10000 boot) [P]
- flights: 11 better / 2 worse / 0 tie for dpp0.5; zero-flat flights: oldtown_easy/P004; two-sided sign p 0.0225 [P]
- rule: CI lower > 0 True, >= 10/14 better True -> **PASS**

#### all (n paired = 13377)

| flight | n | rep5 dpp0.5 | rep5 dpp2d120a1 | diff |
|---|---|---|---|---|
| factory_easy/P005 | 964 | 0.5858 | 0.5103 | +0.0755 |
| factory_hard/P009 | 1831 | 0.5201 | 0.4307 | +0.0894 |
| factory_hard/P010 | 991 | 0.5256 | 0.4440 | +0.0816 |
| factory_hard/P011 | 566 | 0.5186 | 0.4698 | +0.0488 |
| hospital_easy/P004 | 300 | 0.4666 | 0.4510 | +0.0156 |
| hospital_easy/P006 | 557 | 0.6138 | 0.5271 | +0.0868 |
| hospital_easy/P019 | 337 | 0.6444 | 0.6168 | +0.0276 |
| hospital_easy/P025 | 303 | 0.5930 | 0.4815 | +0.1115 |
| oldtown_easy/P000 | 1517 | 0.6633 | 0.5530 | +0.1103 |
| oldtown_easy/P001 | 1457 | 0.6572 | 0.5438 | +0.1134 |
| oldtown_easy/P002 | 1539 | 0.5961 | 0.4736 | +0.1224 |
| oldtown_easy/P004 | 576 | 0.6231 | 0.4886 | +0.1345 |
| oldtown_easy/P005 | 738 | 0.6506 | 0.5283 | +0.1223 |
| oldtown_easy/P007 | 1701 | 0.6411 | 0.5323 | +0.1088 |

- means: dpp0.5 0.5996, dpp2d120a1 0.5013 [P]
- diff +0.0983 [+0.0932, +0.1035] (95 % block CI, 20-frame blocks, seed 0, 10000 boot) [P]
- flights: 14 better / 0 worse / 0 tie for dpp0.5; zero-all flights: none; two-sided sign p 0.0001 [P]
- rule: CI lower > 0 True, >= 10/14 better True -> **PASS**

### Verdict [P]

- flat: +0.0833 [+0.0696, +0.0984], 11/2/0, p 0.0225 -> PASS
- all: +0.0983 [+0.0932, +0.1035], 14/0/0, p 0.0001 -> PASS

### Notes

- Consistency: flat n 2063 and diff 0.0833 match the sign-flipped rep5 line in results/audit/r30_dpp2d_fresh1.md
  (-0.0833 [-0.0977, -0.0701], dpp2d120a1 minus dpp0.5, 1k boot), so this is not an independent second method; tag stays [P].
- Flat 10-of-14: 13 flights have flat frames (oldtown_easy/P004 has 0); 11 favour dpp0.5 (factory_easy/P005, factory_hard/P011 worse).
- Reading: on the same rows where dpp2d120a1 fails +2.75 pts more on flat frames, dpp0.5 also has higher rep5 (+0.083 flat,
  +0.098 all), matching the direction of the DEV tune hint (0.4519 vs 0.3755). rep5 and fail move together here.

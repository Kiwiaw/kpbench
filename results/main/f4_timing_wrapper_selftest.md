# F4 timing wrapper: self-test and dry run (MAIN, 2026-11-29)

Script: tools/f4_timing.py. Prereg: results/main/f4_end_to_end_timing_prereg.md. Nothing below is an end-to-end result.

## Synthetic self-test (busy-wait stages, 25 frames, 4 kept repeats, warm-up repeat 5x slower and dropped)

| point | planted ms (detect, select, match, pose) | A total | B total | planted total | worst stage error | estimators agree |
|---|---|---|---|---|---|---|
| p1 | (4, 1, 6, 3) | 14.00 | 14.00 | 14 | 0.2 % | yes |
| p2 | (4, 1, 12, 4) | 21.00 | 21.00 | 21 | 0.1 % | yes |
| p3 | (4, 3, 6, 3) | 16.00 | 16.00 | 16 | 0.0 % | yes |
| p4 | (4, 20, 12, 4) | 40.00 | 40.00 | 40 | 0.0 % | yes |

ratio p2 / p1: planted 1.500x, A 1.500x, B 1.500x -> recovered

ratio p3 / p1: planted 1.143x, A 1.143x, B 1.143x -> recovered

ratio p4 / p1: planted 2.857x, A 2.857x, B 2.857x -> recovered

negative control (every 4th frame 5x slower in select): A 4.24 ms, B 3.07 ms -> disagreement caught (rule works)

Self-test: PASS (rule: every stage within 5 % of the planted time for both estimators, the 3 ratios within 5 %, estimators agree, negative control caught).

## Dry run: select stage only, MICRO cached candidates (laptop, wrapper execution proof)

detect, match and pose cannot run on the laptop (no flight images or poses since the local_data cleanup), so only the select stage goes through the wrapper here. Selection-only times are already published (results/main/select_time_2026-11-22.md); these rows only show that the wrapper and the agreement rule execute on real picks.

| point | frames | kept repeats | select A ms | select B ms | estimators agree (20 %) |
|---|---|---|---|---|---|
| cube0.5 K100 | 60 | 3 | 0.95 | 0.95 | yes |
| cube0.5 K400 | 60 | 3 | 0.96 | 0.96 | yes |
| dpplazy0.5 K100 | 60 | 3 | 3.70 | 3.63 | yes |
| dpplazy0.5 K400 | 60 | 3 | 23.32 | 19.40 | NO |
| dpp0.5 K100 | 60 | 3 | 25.23 | 25.03 | yes |
| dpp0.5 K400 | 60 | 3 | 306.68 | 283.01 | yes |

Read of the dry run (wrapper behaviour only): 5 of 6 select rows agree; dpplazy0.5 K400 does not (A above B by 20 %: a few slow frames pull the mean, the trimmed mean drops them). This is the same estimator dependence that failed the 24 Nov check, so by rule 2 of the prereg the K400 ratio will be quoted as a range [P] unless the two estimators agree on the full run. Laptop state today differs from 22 Nov (cube0.5 0.95 ms here vs 1.83 ms then), which is why only same-session ratios count.

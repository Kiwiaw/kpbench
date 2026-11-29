# K400 flat rep5, dpp0.5 vs cube0.5, FRESH-1: second method (SUB2, 2026-11-29) [P]

Script: tools/rep5_k400_second.py (own reader, rep5 = row[-2], dict join, exact sums; shares no code with tools/rep5_k400_perflight.py).
Runs: raco_dpp0.5_K400_same_lg_g-cube0.5-fresh-K400 vs raco_cube0.5_K400_same_lg_g-cube0.5-fresh-K400. Reference: results/sub3/rep5_k400_perflight_2026-11-27.md.

| flight | n here | n ref | dpp0.5 here | ref | cube0.5 here | ref | diff here | match |
|---|---|---|---|---|---|---|---|---|
| factory_easy_P005 | 186 | 186 | 0.2306 | 0.2306 | 0.1782 | 0.1782 | +0.0523 | yes |
| factory_hard_P009 | 177 | 177 | 0.2411 | 0.2411 | 0.1890 | 0.1890 | +0.0521 | yes |
| factory_hard_P010 | 20 | 20 | 0.1681 | 0.1681 | 0.1317 | 0.1317 | +0.0364 | yes |
| factory_hard_P011 | 99 | 99 | 0.3066 | 0.3066 | 0.2227 | 0.2227 | +0.0838 | yes |
| hospital_easy_P004 | 124 | 124 | 0.2835 | 0.2835 | 0.2051 | 0.2051 | +0.0784 | yes |
| hospital_easy_P006 | 233 | 233 | 0.3830 | 0.3830 | 0.2357 | 0.2357 | +0.1473 | yes |
| hospital_easy_P019 | 111 | 111 | 0.4012 | 0.4012 | 0.2663 | 0.2663 | +0.1349 | yes |
| hospital_easy_P025 | 217 | 217 | 0.3921 | 0.3921 | 0.2612 | 0.2612 | +0.1308 | yes |
| oldtown_easy_P000 | 121 | 121 | 0.5022 | 0.5022 | 0.3760 | 0.3760 | +0.1263 | yes |
| oldtown_easy_P001 | 338 | 338 | 0.3986 | 0.3986 | 0.2736 | 0.2736 | +0.1250 | yes |
| oldtown_easy_P002 | 297 | 297 | 0.3145 | 0.3145 | 0.2194 | 0.2194 | +0.0951 | yes |
| oldtown_easy_P005 | 60 | 60 | 0.4360 | 0.4360 | 0.3478 | 0.3478 | +0.0882 | yes |
| oldtown_easy_P007 | 80 | 80 | 0.4677 | 0.4677 | 0.3069 | 0.3069 | +0.1608 | yes |

Pooled here: dpp0.5 0.3518 vs cube0.5 0.2455, diff +0.1063, n 2063 over 13 flights (reference 0.3518 vs 0.2455, n 2063).
Flights dpp0.5 higher: 13 of 13. Per-flight rows matching the reference to 4 decimals: 13 of 13.

Verdict: PASS: 0.3518 / 0.2455, n 2063 and 13/13 reproduced by a second code path -> the pooled rep5 values are checked by 2 methods (the intervals were not recomputed here). Scope: aggregation only; both scripts read the bench rep5 column, so the per-frame rep5 value itself is not re-derived.

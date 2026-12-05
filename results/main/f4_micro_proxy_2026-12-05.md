# F4 laptop proxy: select + match + pose per frame on MICRO (MAIN T65, 2026-12-05)

Script: tools/f4_micro_proxy.py. Prereg: results/main/f4_end_to_end_timing_prereg.md. NOT the registered F4 result: MICRO frames (not the 3 FRESH-1 flights), no detect stage (no images on the laptop), pose on the nearest keyframe only (no poses on the laptop, so pose time is a lower bound). Label [P] until step 2 runs on Euler and SUB2 reads it.

Machine: Intel64 Family 6 Model 198 Stepping 2, GenuineIntel, NVIDIA GeForce RTX 5060 Laptop GPU, torch 2.11.0+cu128 CUDA 12.8, OpenCV 4.13.0, cv2 threads 20.

| point | frames | kept repeats | select A (B) ms | match A (B) ms | pose A (B) ms | select+match+pose A (B) ms | ratio to cube0.5 K100 A (B) | median inliers | estimators agree |
|---|---|---|---|---|---|---|---|---|---|
| cube0.5 K100 | 60 | 3 | 1.19 (1.13) | 66.09 (64.06) | 5.91 (1.30) | 73.18 (66.48) | 1.000x (1.000x) | 26 | NO |
| cube0.5 K400 | 60 | 3 | 1.25 (1.11) | 62.33 (61.56) | 2.23 (1.52) | 65.81 (64.19) | 0.899x (0.965x) | 104 | NO |
| dpplazy0.5 K100 | 60 | 3 | 4.24 (4.11) | 64.31 (64.16) | 5.51 (1.13) | 74.05 (69.41) | 1.012x (1.044x) | 32 | NO |
| dpplazy0.5 K400 | 60 | 3 | 30.92 (23.14) | 71.43 (69.92) | 4.07 (1.15) | 106.41 (94.21) | 1.454x (1.417x) | 117 | NO |

## Kill check (dispatch 2026-12-05): repeat-to-repeat spread vs the dpp0.5 - cube0.5 difference

| K | cube0.5 per-repeat ms | dpplazy0.5 per-repeat ms | spread (max range of the two) | difference of medians | separable |
|---|---|---|---|---|---|
| 100 | 74.78 / 73.30 / 69.63 | 81.16 / 74.00 / 72.38 | 8.78 | +0.70 | NO |
| 400 | 66.73 / 65.60 / 65.66 | 106.30 / 105.83 / 113.65 | 7.83 | +40.63 | yes |

Kill (spread > difference at any K -> "cost not separable on laptop", T65 moves to an Euler item): MET.

## Reading

- K100: dpplazy0.5 vs cube0.5 select+match+pose +0.70 ms (A medians) against 8.78 ms repeat spread -> not separable on the laptop; ratio 1.01x (A) / 1.04x (B). The 2.16x selection-only ratio vanishes inside matching (about 64 ms of the 74).
- K400: +40.6 ms against 7.8 ms spread -> separable; 1.45x (A) / 1.42x (B), versus 25.5x selection-only. Selection is 23-31 ms of 94-106 ms.
- Estimators disagree on every row, driven by the pose stage (A 2.2-5.9 ms vs B 1.1-1.5 ms: a few frames with failed RANSAC run all 2000 iterations; heavy tail) and dpplazy0.5 K400 select (30.9 vs 23.1). So every ratio here is [P] by rule 2.
- Kill (dispatch 2026-12-05, spread > difference at any K) is MET at K100: per the dispatch, T65 step 2 goes to an Euler item (FRESH-1 flights, with detect, world map pose); no further laptop iteration.

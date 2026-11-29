# N15 control pickers: self-test and MICRO execution proof (SUB3, 2026-11-29)

Script: tools/n15_layout_controls.py. Prereg: results/sub3/n15_layout_control_prereg.md. MICRO numbers below are NOT evidence (execution proof only).

## Synthetic self-test (2000 uniform keypoints on a plane at 5 m, 640 x 480 px, 20 without depth)

| K | frames | mean NN px random | mean NN px random-spread | frames random-spread larger | fill fails | verdict |
|---|---|---|---|---|---|---|
| 100 | 50 | 29.48 | 32.90 | 47 / 50 | 0 | PASS |
| 400 | 50 | 14.16 | 16.66 | 50 / 50 | 0 | PASS |

Self-test: PASS (rule: K distinct picks with depth on every frame, same picks on a repeat call, mean NN distance larger for random-spread, and larger in >= 35 of 50 frames = sign p 0.0033).

## MICRO cached candidates, picker level (execution proof, not evidence)

The laptop MICRO flight folder (local_data) is gone, so kpbench.evaluate cannot run here and no rep5 or pose value exists for the controls. Run on cache/<flight>_raco.npz instead (as tools/picker_smoke.py): fill check and pixel layout only.

| K | arm | frames | fill fails | mean NN px | ms / frame |
|---|---|---|---|---|---|
| 100 | n15_random | 393 | 0 | 26.27 | 0.1 |
| 100 | n15_rspread | 393 | 0 | 24.81 | 1.6 |
| 100 | cube0.5 | 393 | 0 | 20.65 | 1.0 |
| 100 | dpp0.5 | 393 | 0 | 24.15 | 22.9 |
| 400 | n15_random | 393 | 0 | 12.40 | 0.2 |
| 400 | n15_rspread | 393 | 0 | 11.45 | 2.0 |
| 400 | cube0.5 | 393 | 0 | 10.47 | 1.2 |
| 400 | dpp0.5 | 393 | 0 | 11.25 | 291.4 |

Both controls return K distinct picks with depth on every MICRO frame -> they can be registered as picker names for the FRESH-1 run (Euler). Open: an end-to-end evaluate run of the two controls has not been done anywhere yet.
Seen, not evidence: on real frames the 0.5 m cubes spread picks in metres, not pixels; the pixel NN distance of random-spread is not above random here (the self-test plane is the one geometry where the two agree). The prereg sign caveat (G_layout may be negative) covers this.

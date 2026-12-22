# T80 structured-noise screen on MICRO (engineer 2026-12-22, dispatch 13:45 SUB3)
Screening only: MICRO = 393 flat queries (oldtown/P001 + hospital/P041), laptop GPU, LightGlue, K100, same map. 2 flights: no sign test, no verdict for the paper.

## Step 0: code check of the 21 Dec injection (before any run)
- `pick_nz` (kpbench/pickers.py) draws e ~ N(0,1) once per candidate, seed = [0, crc32('<flight>/<frame>')].
- kpbench.evaluate picks every needed frame separately (query and each map keyframe, ctx = that frame), so the query and the map frames of a pair
  get DIFFERENT draws: independent across the two frames of a pair. Not shared -> the 21 Dec numbers stand, no rerun.
- Kind of noise: independent multiplicative Gaussian per candidate (white in the image). There was one fixed draw: no seed parameter (added today).

## Written before any number (kill line from dispatch 2026-12-22T13:45)
- Structured arms at r = 0.05, inner picker dpp0.5 (only the picker sees the noisy depth):
  - `nz0.05f+dpp0.5` smooth field (mandatory arm): e(u,v) = sqrt(2/4) sum of 4 cosine waves, amplitude N(0,1), frequency uniform in +-1.5 cycles
    per image width/height, random phase; unit variance at every pixel; one field per (flight, frame).
  - `nz0.05b+dpp0.5` per-frame scale bias: one e ~ N(0,1) per (flight, frame) for all candidates.
- Seeds: `nz0.05s<k>+dpp0.5`, k = 1..3 (up to 5 if time), independent noise; seed 0 = the 21 Dec run (97 fails, rep5 0.3638).
- Read: flat fails of 393 and rep5 per arm, next to grid 115 / 0.3031 and dpp2d120a1 109 / 0.2927.
- KILL: seed range at r 0.05 reaches 109, OR a structured arm at r 0.05 gives >= 109 fails or rep5 <= 0.293 -> the 3D advantage is not robust to
  realistic depth error; SUB4 rescopes to pixel-space spreading, the noisy-depth run goes first in the executor queue.

## Result
**Kill NOT met. Structured depth error at 5 % costs nothing measurable (89 and 91 fails vs 90 clean); independent noise costs 1 to 11 frames depending on the draw (91-101), always below pixel DPP (109) and grid (115).**

| arm (MICRO, 393 flat, K100, LightGlue) | flat fails of 393 | flat fail % | rep5 |
|---|---|---|---|
| dpp0.5, clean depth (21 Dec) | 90 | 22.90 | 0.3590 |
| nz0.05b+dpp0.5, per-frame scale bias | 89 | 22.65 | 0.3589 |
| nz0.05f+dpp0.5, smooth field | 91 | 23.16 | 0.3589 |
| nz0.05+dpp0.5, independent, seed 0 (rerun today = 21 Dec: 24.682 %, 0.3638) | 97 | 24.68 | 0.3638 |
| seed 1 | 100 | 25.45 | 0.3637 |
| seed 2 | 92 | 23.41 | 0.3646 |
| seed 3 | 101 | 25.70 | 0.3640 |
| seed 4 | 91 | 23.16 | 0.3631 |
| seed 5 | 92 | 23.41 | 0.3640 |
| independent noise, 6 seeds: range / mean | 91-101 / 95.5 | 23.2-25.7 / 24.3 | 0.3631-0.3646 |
| dpp2d120a1, pixel DPP (21 Dec) | 109 | 27.74 | 0.2927 |
| grid (21 Dec) | 115 | 29.26 | 0.3031 |

- Kill check: seed range tops at 101 < 109; structured arms 91 and 89 < 109, rep5 0.3589 > 0.293. No arm triggers.
- Seed spread is 10 frames (91-101), as large as the 21 Dec single-seed effect (90 -> 97). The honest size of 5 % independent noise on MICRO is +5.5 frames
  on average (+1.4 pt), not +7; the 21 Dec dose-response 92 / 97 / 99 was one draw per level and cannot be read as a curve.
- Structured error is the mild case, as expected from the kernel: a per-frame scale bias only rescales sigma by 1 +- 0.05, and a smooth field keeps
  neighbouring points' relative depth. The harm comes from point-to-point depth jitter, which moves points between cells. This matches the 20 Dec
  predicted-depth arm (edda2s+dpp0.5: 91 fails, rep5 0.3508).
- rep5 puzzle of 21 Dec (rep5 up with noise while fails go up): reproduced on all 6 seeds (+0.004 to +0.006 over clean) and absent in both structured
  arms (0.3589). So it is tied to per-point jitter, not to a shared draw (step 0). Mechanism not shown; the SUB2 recount of 23 Dec should look at it.
- Still screening: 2 flights, the same 393 frames as every earlier MICRO read. The real test stays the held Euler items (A, B and the new
  predicted-depth vs grid item, keypoint-gap-agent queue/_held/Qx-estdepth-vs-grid-3seed.json, kill line written, 13.8 GPU-h [P]).
- Code: `nz<r>[f|b][s<seed>]+<picker>` in kpbench/pickers.py (default = the old draw, regression exact). Rows: results/eval/micro/raco_nz0.05*_K100_lg.json.gz.
- Moved to 23 Dec by the dispatch: seeds at r 0.10, r 0.20, depth-dropout arm.

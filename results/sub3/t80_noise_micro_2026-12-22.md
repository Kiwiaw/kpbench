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

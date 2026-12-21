# T80 noise screen on MICRO (engineer 2026-12-21, dispatch 17:55 SUB3)
Screening only: MICRO = 393 flat queries (oldtown/P001 + hospital/P041), laptop GPU, LightGlue, K100, same map. 2 flights, so no sign test and no verdict for the paper.

## Written before any number (kill line from dispatch 2026-12-21T17:55)
- Arms: dpp0.5 fed per-frame relative depth noise z(1 + r e), e ~ N(0,1) fixed per (flight, frame) (picker `nz<r>+dpp0.5`), r = 0 / 0.02 / 0.05 / 0.10; depth-free references grid and dpp2d120a1.
- Read: flat fail % (count of 393) and rep5 per arm.
- KILL: at r = 0.05, dpp0.5 rep5 <= dpp2d120a1 rep5, OR dpp0.5 flat fail count >= grid's -> the 3D advantage needs ground-truth depth; SUB4 rescopes, the noisy-depth DEV run goes first in the queue once Euler is back.
- Otherwise: kill not met, the Euler items A/B (held) stay the real test.

## Result
**Kill NOT met.** At 5 % depth noise dpp0.5 keeps its repeatability lead over the depth-free pickers and stays below grid's fail count. Fail count rises with noise (+7 frames at 5 %, +9 at 10 %).

| arm (MICRO, 393 flat, K100, lg) | flat fails of 393 | flat fail % | rep5 |
|---|---|---|---|
| dpp0.5 (r 0) | 90 | 22.90 | 0.3590 |
| nz0.02+dpp0.5 | 92 | 23.41 | 0.3619 |
| nz0.05+dpp0.5 | 97 | 24.68 | 0.3638 |
| nz0.1+dpp0.5 | 99 | 25.19 | 0.3646 |
| dpp2d120a1 (pixel DPP) | 109 | 27.74 | 0.2927 |
| grid | 115 | 29.26 | 0.3031 |

- Kill check at r 0.05: rep5 0.3638 > 0.2927 (dpp2d) and fails 97 < 115 (grid) -> both arms of the kill fail to trigger.
- Reading: noise costs fail (about half of the 25-frame lead over grid at r 0.10 is kept: 99 vs 115) but not repeatability (rep5 even +0.006, noise only perturbs which strong point wins a cell). Agrees with the da2s arm of 20 Dec (23.155 %, rep5 0.3508, aligned rel. error 0.10-0.24).
- 2 flights, rows in results/eval/micro (raco_nz*_K100_lg.json.gz); the real test stays the held Euler items A/B (1813 flat frames).

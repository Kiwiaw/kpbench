# T80 noise screen on MICRO (engineer 2026-12-21, dispatch 17:55 SUB3)
Screening only: MICRO = 393 flat queries (oldtown/P001 + hospital/P041), laptop GPU, LightGlue, K100, same map. 2 flights, so no sign test and no verdict for the paper.

## Written before any number (kill line from dispatch 2026-12-21T17:55)
- Arms: dpp0.5 fed per-frame relative depth noise z(1 + r e), e ~ N(0,1) fixed per (flight, frame) (picker `nz<r>+dpp0.5`), r = 0 / 0.02 / 0.05 / 0.10; depth-free references grid and dpp2d120a1.
- Read: flat fail % (count of 393) and rep5 per arm.
- KILL: at r = 0.05, dpp0.5 rep5 <= dpp2d120a1 rep5, OR dpp0.5 flat fail count >= grid's -> the 3D advantage needs ground-truth depth; SUB4 rescopes, the noisy-depth DEV run goes first in the queue once Euler is back.
- Otherwise: kill not met, the Euler items A/B (held) stay the real test.

## Result
(filled after the run)

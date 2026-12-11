# SUB3 noisy-depth check: prereg card (11 Dec 2026, dispatch 2026-12-11T13:40 SUB3)

Written before any noisy-depth fail number exists. Nothing is submitted today; the full run is an item for the next Euler ask.

## Question
Does dpp0.5 keep its flat-frame gain over grid when the depth it reads is noisy? Why it matters: the depth-free variant already lost, dpp2d120a1 vs dpp0.5 +2.75 pt [+1.08,+4.90] REVERT, about the size of the whole board gain (dpp0.5 192 vs grid 247 of 1813 flat, +3.03 pt [+1.30,+4.87]); the use case (down-facing VIO) has no GT depth on board.

## Arms (fixed now)
- Picker `dpp0.5` fed z' = z x (1 + r x e), e ~ N(0, 1) i.i.d. per candidate, r in {0.01, 0.05, 0.10}; z' clipped at 0.01 x z from below. Seed per frame = hash of (flight, frame) with numpy seed 0, so the same frame gets the same noise in every run.
- Only the picker sees z'. Matching, PnP and the fail rule use the clean data (the noise models the selector's depth source, not the map).
- Comparator: grid (no depth), same 31 board flights, K100, LightGlue, `--map same`, 2 deg / 25 cm rule; committed grid rows (247 of 1813 flat) are reused.

## Read
Per level: flat fail dpp0.5(noisy) - grid on the 1813 board flat frames, paired, flight-block bootstrap 95 % CI (kpbench.stats, as for the +3.03 pt headline), plus flights better / worse.
- robust = CI upper bound < 0 at r = 0.05.
- GT-depth only = CI covers 0 already at r = 0.01: method is GT-depth only, the paper is diagnosis only (dispatch kill).
- In between (passes at 0.01, fails at 0.05): reported as "needs depth better than 5 %"; no new picker tuned.
Descriptive only: all-frames fail and rep5 per level.

## Smoke (laptop, today; no fail number)
On cached candidates of the 2 MICRO flights (cache/*_raco.npz; the MICRO flight data itself was removed by the local_data cleanup, so no harness run is possible on the laptop): pick overlap with the noise-free picks at the 3 levels. Kill: overlap 100 % at r = 0.10 = noise does not reach the picker, fix before any ask.

## To build before the ask
A picker string for kpbench.run, e.g. `nz0.05+dpp0.5` (depth-noise wrapper in kpbench/pickers.py parse()), with a test that `nz0+dpp0.5` returns the dpp0.5 picks exactly. Cost [P]: 3 arms x 2.76 GPU-h (board K100 per arm, queue estimate scaled 18571/13440) = 8.3 GPU-h.

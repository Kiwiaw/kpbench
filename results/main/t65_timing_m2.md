# T65 step 2: second-method picker-stage timing, K100, 480 frames (same frames as step 1) [P]

tools/t65_timing_m2.py: 20 % trimmed mean of 5 repeats, picker order shuffled per repeat (seed 0), perf_counter_ns. Step 1 = tools/t65_cpu_timing.py (fastest of 3, fixed order), results/main/t65_cpu_timing.md.

| picker | median ms (B) | median / grid (B) | step 1 ratio (A) | B / A - 1 |
|---|---|---|---|---|
| dpp0.5 | 60.882 | 44.72x | 52.62x | -15.0 % |
| dpplazy0.5 | 8.155 | 5.99x | 5.98x | +0.2 % |
| cube0.5 | 3.304 | 2.43x | 2.74x | -11.4 % |
| grid | 1.362 | 1.00x | - | - |
| sd | 0.029 | 0.02x | - | - |

dpplazy0.5 returned the dpp0.5 picks in the same order on 480 of 480 frames.

Kill (any pick mismatch, or any ratio > 10 % off step 1): largest ratio gap 15.0 % -> MET.
Limits: laptop CPU, picker call only, MICRO-cache flights; end-to-end per-frame time still needs Euler (images). Tag [P].

## Reading (engineer 2026-12-16)
- Kill MET on the ratio rule: dpp0.5 44.7x vs 52.6x (-15 %), cube0.5 2.43x vs 2.74x (-11 %). Picks identical 480/480 (ordered), so no pick-mismatch kill.
- dpplazy0.5 is stable across methods and runs: 5.99x vs 5.98x (step 1 rerun 6.1x). It is the implementation the paper quotes.
- dpp0.5 plain greedy moves with load and estimator: 44.7x (B), 52.6x (A), 67x (A rerun 15 Dec). Not a fixed number -> the "52.6x" sentence is frozen; quote "about 45-67x grid, plain greedy" only as a range, or drop it in favour of dpplazy0.5 6.0x.
- cube0.5 2.4-2.7x grid.

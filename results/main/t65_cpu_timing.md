# T65 step 1: picker-stage CPU time per frame, K100, 480 frames of 6 cached flights [P]

tools/t65_cpu_timing.py (dispatch 2026-12-15 11:15 MAIN). Picker call only, fastest of 3 repeats, pickers interleaved per frame. Flights: hospital_P041 67, oldtown_P000 89, oldtown_P001 99, oldtown_P002 104, oldtown_P006 57, oldtown_P007 64 (raco candidates, query frames f % 10 != 0, evenly strided). Candidates per frame: median 2000 (min 2000, max 2000). Machine: Intel64 Family 6 Model 198 Stepping 2, GenuineIntel, 20 logical cores, numpy 2.4.2, Python 3.14.2.

| picker | board flat fail (of 1813) | median ms | p10 ms | p90 ms | IQR ms | per-flight medians ms (min-max) | median / grid | per-flight ratio to grid (min-max) |
|---|---|---|---|---|---|---|---|---|
| dpp0.5 | 192 (10.6 %) | 36.779 | 23.119 | 55.641 | 16.192 | 28.454-48.955 | 52.62x | 40.24x-68.26x |
| dpplazy0.5 | 192 (same picks) | 4.182 | 2.673 | 7.290 | 2.058 | 3.579-4.636 | 5.98x | 4.26x-9.41x |
| cube0.5 | 227 (12.5 %) | 1.917 | 1.070 | 2.577 | 0.387 | 1.751-2.051 | 2.74x | 2.19x-3.55x |
| grid | 247 (13.6 %) | 0.699 | 0.419 | 1.086 | 0.319 | 0.493-0.893 | 1.00x | 1.00x-1.00x |
| sd | 295 (16.3 %) | 0.005 | 0.003 | 0.007 | 0.001 | 0.004-0.005 | 0.01x | 0.01x-0.01x |

dpplazy0.5 returned the dpp0.5 pick set on 480 of 480 frames.

Kill check (dispatch: dpp0.5 > 2x grid -> cost is a limitation, cube0.5 named the cheap option): dpp0.5 52.6x grid -> MET; dpplazy0.5 (same picks) 6.0x grid -> MET.

Toy reading: at 10 frames/s a frame has 100 ms; the picker share of that budget is median / 100 ms.
Limits: laptop CPU, pure numpy, cached candidates (no detect/match/pose; end-to-end timing stays the Euler step of T65), MICRO-cache flights, not the 31 board flights. Tag [P].

## Reading (engineer 2026-12-15)
- Run-to-run noise: an identical earlier run the same hour gave medians dpp0.5 27.65, dpplazy0.5 2.50, cube0.5 1.10, grid 0.41, sd 0.005 ms (laptop load); absolute ms move ~35-70 %, ratios to grid stay close (dpp0.5 67x vs 53x, dpplazy0.5 6.1x vs 6.0x, cube0.5 2.7x vs 2.7x). Quote ratios, not ms. [P]
- Dispatch kill MET: dpp0.5 > 2x grid in both implementations. The board's 192/1813 picks cost about 4 ms per frame with the lazy update (6x grid, 2x cube0.5) and about 37 ms with the plain greedy update.
- Toy: at 10 frames/s (100 ms per frame) dpplazy0.5 uses ~4 % of the budget, cube0.5 ~2 %, grid ~0.7 %.
- For the paper: cost is a stated limitation; cube0.5 (227/1813, 2.7x grid) is the cheap option; dpplazy0.5 is the implementation to quote (same picks on 480/480 frames).

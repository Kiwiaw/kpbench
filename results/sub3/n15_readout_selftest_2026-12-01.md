# N15 read-out: planted self-test on the FRESH-1 layout (SUB3, T64 step 3, engineer 2026-12-01)

Gist: the one pre-registered N15 read (results/sub3/n15_layout_control_prereg.md) now runs end to end in `tools/n15_readout.py`. Planted G values come back exactly, and every case with G_claim <= G_layout gives KILL. No control rep5 value exists yet (laptop has no flight data); nothing here is evidence.

Command: `python tools/n15_readout.py --self-test` (exit 0 = PASS). Real read later: `python tools/n15_readout.py --random-run <run> --rspread-run <run>`.

Layout: the committed FRESH-1 flat frames (flight, frame id) of the two claim rows (raco_dpp0.5 / raco_cube0.5 K400, results/runs), n 2063 over 13 flights, 20-frame blocks. dpp0.5 and cube0.5 per-flight means = the committed ones (pooled 0.3518 / 0.2455). The two control arms are planted: rspread = cube - 0.02 per flight, random = rspread - G_layout. Per-frame noise (shared frame term sd 0.03 + own term sd 0.015), zero-mean inside each flight.

Frozen settings (single source, referenced not copied): results/sub3/n15_arms_frozen.json: arms `n15_random`, `n15_rspread` (= 0.5 m), claim runs, draw seed = pickers.frame_seed per frame (one draw, no replicates), bootstrap 10000 draws, seed list [0], 20-frame blocks.

| case | planted G_claim | planted G_layout | recovered G_claim / G_layout | G_claim - G_layout [95 % block] | kappa dpp > cube | n / flights | verdict | expected |
|---|---|---|---|---|---|---|---|---|
| A | 0.1063 | 0.0300 | 0.1063 / 0.0300 | +0.0763 [+0.0705, +0.0821] | 13 / 13 | 2063 / 13 | KEEP | KEEP |
| B (equal) | 0.1063 | 0.1063 | 0.1063 / 0.1063 | -0.0000 [-0.0058, +0.0057] | 13 / 13 | 2063 / 13 | KILL | KILL |
| C (layout larger) | 0.1063 | 0.1500 | 0.1063 / 0.1500 | -0.0437 [-0.0495, -0.0379] | 13 / 13 | 2063 / 13 | KILL | KILL |
| D (G_layout < 0) | 0.1063 | -0.0200 | 0.1063 / -0.0200 | +0.1263 [+0.1205, +0.1321] | 13 / 13 | 2063 / 13 | KEEP + sign caveat flag | KEEP |
| E (dpp below cube in 4 flights) | 0.1063 | 0.0300 | 0.1063 / 0.0300 | +0.0763 [+0.0510, +0.1029] | 9 / 13 | 2063 / 13 | INCONCLUSIVE | INCONCLUSIVE |
| F (one flight dropped) | n/a | 0.0300 | 0.1117 / 0.0300 | +0.0817 [+0.0761, +0.0872] | 12 / 13 | 1877 / 12 | INVALID (validity) | INVALID |

- Recovered G values match the planted ones to < 1e-9; per-flight kappa matches the planted kappa to 3e-16.
- Every planted G_claim - G_layout lies inside its interval.
- Case A also passes the validity check: pooled 0.3518 / 0.2455 reproduced.

Catch: the flight-cluster interval of G_layout has zero width here ([+0.0300, +0.0300]), because the planted gap is the same in every flight. On real rows it will be wider. The verdict uses the block interval only, as the prereg says.

Left: the FRESH-1 K400 end-to-end run of both controls (Euler, post-FREEZE job), then this read, run once.

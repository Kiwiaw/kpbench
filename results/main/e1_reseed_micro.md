# E1 trimmed (objection 24): solver re-seed on the 70 all-rule fails, MICRO, retrieval top 10, 29 Dec 2026: SCREENING

Rule fixed first: results/main/kill_lines_2026-12-29.md. Script: `python tools/eng_2026-12-29.py reseed`. K100, LightGlue, 70 frames.
Seed k = order of the correspondences handed to the PnP RANSAC (bench.PNP_SEED). Seed 0 reproduces: 0 of 70 pass under each of the four rules.

Frames of the 70 that pass (2 deg / 25 cm):

| rule | seed 0 | seed 1 | seed 2 | seed 3 |
|---|---|---|---|---|
| grid | 0 | 0 | 0 | 0 |
| score ranking (sd) | 0 | 0 | 0 | 1 |
| dpp0.5 | 0 | 1 | 1 | 1 |
| cube0.5 | 0 | 1 | 2 | 2 |

Frames that pass under at least one rule at at least one of seeds 1-3: 5 of 70 (4 in "pose under every rule", 1 mixed, 0 in "no pose").

KILL NOT MET, at the edge (5 moved, kill = fewer than 5): the all-fail headline is printed WITH its re-seed range. Per rule and seed at most
2 of 70 frames change, so "70 all-rule fails" reads "65 to 70 depending on the solver seed" on MICRO; the board number (150 of 192) still
needs the same re-seed on Euler before it is quoted as exact.

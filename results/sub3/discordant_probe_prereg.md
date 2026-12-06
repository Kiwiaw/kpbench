# Discordant-frame probe (SUB3 experiment (e), ticket T73): pre-registration

Written 2026-12-06 by the engineer before any outcome value of the probe is read. Descriptive analysis only; no mechanism claim (T33 null 6/6 closed the on-plane line; Fable 6 Dec: no causal wording).

## Question
On board frames where dpp0.5 succeeds and grid fails, do dpp0.5's matches carry more LightGlue inliers, and are those inliers spread wider in the image, than on frames where both succeed?

## Frames and sets
- Board flat frames at K100: the 1813 flat frames of the 31 board flights (plane label as on the board; same files as J2b, results/main/j2_cube_vs_grid.md).
- Success = pose found and err <= 25 cm and rot <= 2 deg (the board line, kpbench/stats.py, not changed). Fail otherwise.
- D (discordant) = dpp0.5 success AND grid fail. S (concordant success) = both succeed. The reverse set (grid success, dpp0.5 fail) is reported as a count only.
- Unit of independence: flight. Flights with fewer than 3 frames in D are excluded from the test and counted (stated now, not after the read).

## Read-outs
- R1 inlier count: delta = n_inl(dpp0.5) - n_inl(grid) per frame (committed rows, column n_inl). Per flight: median delta over D minus median delta over S.
- R2 inlier image coverage: convex-hull area of the dpp0.5 inlier pixels / image area, same contrast. NOT EVALUABLE on committed rows (schema check below); needs a matches dump on Euler (wait step, Kinga's yes, shared submission window).

## Test and kill
- Per read-out: flight sign test (two-sided) and 95 % flight block bootstrap CI (kpbench.stats, seed 0, 10 000 draws) of the per-flight contrast.
- Kill: the CI of R1 includes 0 -> "inlier count does not separate discordant frames"; the probe says nothing about why dpp0.5 wins. Same rule for R2 when it exists.
- One comparison per read-out (2 total), no subgroup or threshold search; any further cut is labelled exploratory.

## Schema check (2026-12-06, keys and counts only, no values read)
Committed results/runs raco_dpp0.5_K100_same_lg and raco_grid_K100_same_lg: 31 flights each, 18571 rows each, 10 columns (flight, q, err_cm, rot_deg, n_sel, n_match, n_inl, rep1, rep5, rep10), picks empty in 0 of 31 files -> R1 evaluable now (analyst), R2 not (no pick or inlier coordinates).

# N15 controls registered as picker names (SUB3, T64 step 2, engineer 2026-11-30)

Gist: `n15_random` and `n15_rspread` (0.5 m default, `n15_rspread<size>` for other cube sizes) are now `pickers.parse` names, so kpbench.run / evaluate can run them on Euler. Same picks as the reference tool on every MICRO frame. No rep5 value (laptop has no flight data).

Command: `python tools/n15_layout_controls.py --parsecheck --cache <kpbench>/cache`

| check | result |
|---|---|
| parse vs tools/n15_layout_controls.py, 393 MICRO cached frames, K100 and K400, both arms | 0 of 1572 frame-runs differ: PASS |
| mutation: parse name swapped to 0.4 m cubes | 393 of 393 frames differ at K100 (the check can fail) |
| kappa = (rep5 - rep5_rspread) / (1 - rep5_rspread), planted per-flight values (13 flights), edge cases kappa(r0, r0) = 0, kappa(1, r0) = 1, toy 0.40 / 0.25 -> 0.20 | PASS |
| synthetic layout self-test (29 Nov) re-run | PASS |

Not done: `python -m kpbench.evaluate --picker n15_random` on MICRO (local_data flight folder is gone on the laptop). The end-to-end N15 run (FRESH-1 flat K400, arms dpp0.5 / cube0.5 / n15_random / n15_rspread) stays an Euler item inside the one post-FREEZE job.

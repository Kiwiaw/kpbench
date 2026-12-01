# Single post-FREEZE Euler job: spec (MAIN T65 step 2a, 2026-12-01)

Nothing is submitted. The job starts only after Kinga's A/B answer, or under the default B-lite at 2026-12-03 12:00.

- ssh euler 5 s test, 2026-12-01 16:40: PASS (the VPN was up; nothing was sent).
- Picker strings: dry-run parse on the MICRO cache (`python tools/postfreeze_parse.py`, 393 frames). Every string returns K distinct valid indices on 393/393 frames at every K used: n15_random, grid, cube0.5, dpp0.5 and dpplazy0.5 at K 50/100/200/400, n15_rspread0.5 at K400, dpp2d120a1 at K100. 0 items cut on parse.
- Common run settings: raco, lg, ap3p, map same, through kpbench.run only.
- "random" in items 1, 2 and 6 means `n15_random` (score-blind, frame-seeded). Arm string and seed are frozen in results/sub3/n15_arms_frozen.json. That file is referenced here, not copied.

## Items (11:20 dispatch order)

| # | item | arms x split x K | prereg committed | GPU-h estimate [P] |
|---|---|---|---|---|
| 1 | F4 timing: detect + select + match + pose for the 4 cost points + rows 3b/4b; selection-only time per frame for random / grid / cube0.5 / dpp0.5 / dpplazy0.5 at K 50/100/200/400 | 3 fixed FRESH-1 flights | yes for the 4 points (results/main/f4_end_to_end_timing_prereg.md); the selection-only K grid is descriptive | 0.3 |
| 2 | random K100 fail control | n15_random x (31-flight board + FRESH-1) x K100 | **no** (the MAIN random-K100 prereg is the analyst's judging (a) step, not yet written) | 2.8 + 2.0 = 4.8 |
| 3 | N15 layout control | n15_random, n15_rspread0.5 x FRESH-1 x K400 | yes (results/sub3/n15_layout_control_prereg.md; read-out tools/n15_readout.py, self-test PASS 1 Dec) | 4.0 |
| 4 | T59/T33 dump | dpp0.5, cube0.5, dpp2d120a1 x FRESH-1 (13 flights, 39 arm-flights) x K100, --save-picks --save-inliers | yes (results/sub3/mediation_prereg_2026-11-26.md + addendum ee2a0a51); read-out tested (tools/t59_readout.py --self-test: planted PASS, null KILL, empty bin NOT EVALUABLE) | 6.0 |
| 5 | per-frame rep5 K400 re-derivation, n 2063 | existing FRESH-1 K400 rows, CPU | no prereg needed for a second-method audit (SUB2 rule: 2 methods agree) | 0 |
| 6 | flat fail at K50 / K200 on DEV | random, grid, cube0.5, dpp0.5 x DEV (12 flights) x 2 K | **no** | 8 x 0.4 = 3.2 |
| 7 | depth-noise ladder | not specified | **no** (analyst judging (b) step not written) | cut |

The estimates come from the queue's expected_gpu_hours: about 2.0 GPU-h per arm on FRESH-1 (a 2-arm FRESH gate = 4.0) and 0.4 per arm on DEV (Q221: 12 trials, 4.8). The board is scaled by 18571 / 13440 frames. All are [P]: none is a measured sacct time.

## Budget against 12 GPU-h

- Items 1-5: 0.3 + 4.8 + 4.0 + 6.0 + 0 = **15.1 GPU-h > 12**, before item 6 (3.2) or 7.
- The kill rule: cut 7, then 6. Items 1-5 alone still exceed 12 by 3.1.
- Item 2 has no committed prereg, so under the rule it is removed at submit time unless its prereg lands first. Without item 2: 0.3 + 4.0 + 6.0 + 0 = **10.3 GPU-h <= 12**.
- Owner question (with A/B): (a) run items 1, 3, 4, 5 = 10.3 GPU-h; or (b) also item 2 if its prereg is committed before submit and the budget is raised to ~15 GPU-h, or item 2 runs on FRESH-1 only (2.0 -> 12.3).

# N19: SSC (2D ANMS) and score-blind random controls on the board, pre-registration (SUB4/MAIN, engineer 2026-12-07)

Written before any N19 row exists. Dispatch 2026-12-07T13:20 SUB4. Controls for the paper claim, not gate candidates: no incumbent change, no held-out shot.

## Why
Positioning ed. 42: SSC (Bailo et al. 2018) is the standard 2D spread baseline the board still owes; a score-blind random pick is the floor that separates "spread" from "score". Only SSC evidence so far: ssc_smoke1, 6 DEV trials, best 19.424 % DEV flat (tuned, not the board setting).

## Arms (board protocol, unchanged)
- ssc = ssc1p2000 (default parameters, no tuning: square covering over the strongest 2000 candidates with depth, ~1*K kept, K strongest).
- n15_random = K candidates with depth uniformly at random, seeded per frame (pickers.pick_n15_random, same as the N15 control).
- Reference: dpp0.5 board rows (192 of 1813 flat); grid (247) and cube0.5 (227) board rows reported alongside, no new runs.
- raco detector, K100, map same, LightGlue, AP3P, 31 board flights (euler/flights.txt), 18571 queries.

## Endpoint and test
- Flat fail count on the 1813 board flat frames (plane_frac >= 0.85; fail = no pose or > 25 cm or > 2 deg). Unit of independence: flight.
- Per arm vs dpp0.5: paired difference (kpbench.stats.paired_diff, block bootstrap, seed 0) + flight sign test (two-sided). 2 comparisons, Holm over the 2.
- Before reading: the rows must pass the T65 self-check style recount (18571 rows per arm, 1813 flat).

## Read-outs fixed now
- SSC: "dpp0.5 beats the 2D standard baseline" only if the paired 95 % CI of (ssc - dpp0.5) is > 0 AND Holm-adjusted flight sign p < 0.05.
  KILL for that sentence: ssc within 18 frames of dpp0.5 (<= 210 flat fails, the T65 TOST margin, 1 pt of 1813) or better -> paper says "3D-uniform picking ties the 2D ANMS baseline at K100" and SUB4 rewrites the novelty paragraph.
- random: reported as the floor. If random <= 247 (grid) flat fails -> "score-blind spread alone matches grid" is stated; no further arm.
- Anything else (all-frames, vflat, rep5) is reported as exploratory, labelled so.

## Cost and gate to run
- 2 arms x 31 flights at K100, one run.sbatch job: `MATCHER=lg RUNS="raco:ssc:100:same raco:n15_random:100:same" sbatch euler/run.sbatch` [P] about one board pair.
- Runs only after: this commit, Kinga's yes, and a passing 5 s ssh euler test. Queue nothing today.

## Smoke (7 Dec, laptop, tools/n19_smoke.py)
60 MICRO frames, K100: ssc 60/60 return 100 distinct valid picks, deterministic 60/60; n15_random 60/60, deterministic 60/60. Dispatch kill (either picker fails to return K picks on any frame) not met. No fail number read.

## Addendum 2026-12-09 (engineer, dispatch 2026-12-09T13:15 SUB4), written before any N19 row exists
- Check: this file entered git in b21a8c0c (7 Dec 15:07) and is unchanged since; results/runs has no ssc / n15_random rows -> rule fixed without outcome data. The SSC KILL (<= 210 flat fails) above is not edited.
- Extra read rule (wording only, no new test): if |ssc - dpp0.5| <= 26 flat fails of 1813 (1.44 pt, the DEV 10 % guard of the 9 Dec power note), the paper claim is worded "spreading" (any 2D/3D spread), not "DPP". Applies together with, never instead of, the KILL.

## Addendum 2 2026-12-20 (engineer, dispatch 2026-12-20T13:15 SUB4, T75 step 2), written before any N19 row exists
- Check: results/runs still has no ssc / n15_random board rows (`ls results/runs | grep -E 'ssc|n15_random'` empty); the rules above are unedited.
- What counts AGAINST the incumbent (dpp0.5, 192 of 1813 flat), fixed now so a surprise is named before the read:
  1. ssc <= 210 flat fails (existing KILL): no "beats 2D ANMS" sentence.
  2. ssc < 192 with paired CI (ssc - dpp0.5) entirely < 0 and Holm flight sign p < 0.05: a default-parameter 2D baseline beats the incumbent -> SUB4 flags the paper claim as void at K100 and dispatch reopens MAIN with ssc as the gate candidate (DEV gate first, never straight to held-out).
  3. n15_random <= 210 flat fails: score-blind random spread ties the incumbent -> "spread, not DPP or score" wording is forced (stronger than the 26-fail rule) and SUB3's rep5 line is reported against random too.
- Expected (for the record, not a rule): ssc loses (only SSC number: ssc_smoke1 19.424 % DEV flat vs dpp0.5 14.42 %).
- Cost updated from the 19 Dec laptop timing (hospital/P041 K100 lg, 530 rows: ssc 74 s, n15_random 49 s vs dpp0.5 69 s, scaled from the 2.76 GPU-h dpp0.5 card): ssc 2.96 + random 1.96 = 4.9 GPU-h [P], night 2 with T80 item B.

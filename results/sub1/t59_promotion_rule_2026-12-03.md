# T59 promotion rule: when inlier spread becomes a guard (engineer 2026-12-03, dispatch 13:20 SUB1). Written before any item-4 row exists

Gist: the T59 read-out (one read, tools/t59_readout.py, rule of results/sub3/mediation_prereg_2026-11-26.md + 30 Nov addendum) can PASS or KILL. A PASS alone does NOT make inlier spread a SUB3 / MAIN guard. It becomes one only if three extra checks also hold, all fixed here before the post-FREEZE job item 4 (T33/T59 dump, FRESH-1, K100) has produced a single pick or inlier.

## State when written
- Item 4 has not been submitted (Euler unreachable 3 Dec 13:20; dispatch cut it from the 13:00 submit). No FRESH-1 picks or inliers dump exists on Euler or the laptop.
- Null calibration of the read-out: 2 of 50 null 95 % CIs exclude 0 = **4.0 %** (results/sub1/t59_null_calib_2026-12-02.md); second method in results/audit/2026-12-03_t59_null_postfreeze.md.

## Rule (all four must hold; else spread stays a descriptive hypothesis, no guard)
1. **Read-out PASS** as pre-registered: d = weighted over the 4 n_inl bins of fail % (spread <= bin median) minus fail % (spread > median); flight-cluster bootstrap over the 13 FRESH-1 flights, 10000 draws, seed 0; 95 % CI lower bound > 0 AND d > 0 in >= 3 of 4 bins.
2. **Flight sign**: per-flight d (the same statistic computed on one flight's observations, bins with an empty side left out of that flight's weighted mean) > 0 on **>= 9 of 13** flights. A flight with no evaluable bin counts as NOT > 0. (Sign test reference: 9/13 one-sided p = 0.13, so this is a consistency floor, not a test.)
3. **Without hospital_easy_P006**: drop that flight, recompute d and the flight bootstrap over the 12 others (same draws / seed rule): d > 0 AND CI lower bound > 0. (Reason: P006 carried -18 of the -33 frame FRESH-1 K100 dpp0.5-cube0.5 flat gap = 55 %, results/audit/2026-11-29_f3_lofo.md, recounted in results/audit/2026-11-30_f3_second_method.md.)
4. **Not NOT-EVALUABLE**: every one of the 4 bins has both sides filled on the full 13 flights (as the read-out already requires).

Report next to the verdict, always: "expected false-positive rate of check 1 under the null: 4.0 % (2/50; exact 95 % binomial about 0.5-14 %)". Checks 2-3 can only lower that rate.

## What a promoted guard means
- SUB3: a candidate picker may not be reported as "keeps uniformity" if its flat inlier spread (hull area / image area, n_inl-binned as above) is lower than the incumbent's on the same frames.
- MAIN: spread is reported as a second per-frame endpoint next to flat fail % (10.6 % dpp0.5 on the board); it never enters the gate rule (kpbench/stats.py unchanged).

## Kill / close
- Any of checks 1-4 fails -> T59 closes; flat fail % stays the only per-frame endpoint; ed. 39 may say "spread does not explain flat failure once inlier count is fixed (FRESH-1, 13 flights)".
- One read only. No second bin layout, no other K, no re-read on DEV or the board.

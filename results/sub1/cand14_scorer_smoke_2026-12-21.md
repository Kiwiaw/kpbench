# SUB1 candidate 14: real-row scorer + MICRO smoke (engineer 2026-12-21, dispatch 17:55 / 18:05 SUB1, T95)
Pipeline check only. No predictor value, AUROC or contrast was printed or looked at (prereg frozen; MICRO never enters the tally).

**Result: the scorer runs end to end on real rows; the real read is Euler-blocked (no local board rows carry inliers) -> T95 read parked until VPN.**

- Addenda already committed before any score: 19 Dec (P1 lambda_min, P2 per inlier, P3 lambda_min/lambda_max, rule 5 vs rep5, Holm 3, no-pose dropped, K100 + K400) and 20 Dec (n_inl bins 28 / 49, x4 at K400, bins 1-2 decide). Nothing new needed today.
- New `tools/sub1_cand14_score.py`: rows -> per flat query Schur centre-block eigenvalues -> P1-P3 and rep5 AUROC (mid-ranks; unit check 0.875 on a toy case) -> rule 5 paired diff with flight bootstrap and Holm lower bounds, all frames and bins 1-2. `--smoke` prints coverage and finiteness only. Rules 1-4 of 11 Dec not in it yet (next engineer step).
- Smoke rows: fresh `kpbench.run --save-picks --save-inliers`, dpp0.5 + grid, K100, lg, oldtown/P001 + hospital/P041 (laptop GPU, scratch results dir, nothing under results/runs).
  - 786 flat MICRO queries (2 pickers x 393): 31 no pose (dropped, primary rule), 0 missing fields, 0 with < 4 inliers with depth, 755 scored; len(inliers) = row n_inl on all.
  - all / bin 1 (n 265) / bin 2 (n 240): both classes present, every number finite.
- Local row files: 101 runs keep picks, all on at most 2 flights (MICRO); 0 runs carry the inlier field. So the 31-flight K100 and K400 rows must come from the held Euler items (Qx-sub1-cand14-k100 / -k400).

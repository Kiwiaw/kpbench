# SUB1 candidate 14: addendum 2 (engineer 2026-12-20, dispatch 13:15 SUB1, T95 step 2)
Written before any score. Still no cand14 value on real rows has been computed: the board rows hold no picks or inliers, so P1-P3 cannot be formed (rows with inliers exist only for MICRO hospital/P041 dry runs, 17-18 Dec). **Read: waits rows** (Qx-sub1-cand14-k100, then Qx-sub1-cand14-k400).

1. **n_inl bins for item 8 are now fixed**: the frozen T11 bins `results/main/t11_ninl_bins.json` (edges 28 / 49 / 66 inliers, quartiles of pooled flat K100 board rows, written 20 Dec before this addendum). At K400 the same edges are scaled by 4 (112 / 196 / 264), because n_inl scales about linearly with K (FRESH-1 K400 rows carry 3.9-4.0 x the K100 inliers).
2. **Only bins 1-2 decide** the inlier-count control: in bins 3-4 the board has <= 9 flat fails for dpp0.5 / cube0.5 / grid (T11 note), too few for an AUROC. A predictor whose rule-5 gain over rep5 vanishes in bins 1-2 (flight-bootstrap lower bound <= 0 in both) = restates n_inl = FAIL. Bins 3-4 are reported, never decide.
3. **K400 cost** (prereg item 5 left it unsized): held item keypoint-gap-agent queue/_held/Qx-sub1-cand14-k400.json, 20.7 GPU-h [P] for dpp0.5 / grid / sd (6.9 per arm, one arm per 12 GPU-h night), about 48 MB. Runs only after a K100 pass.
Nothing else in the 11 Dec / 16 Dec / 19 Dec registrations changes.

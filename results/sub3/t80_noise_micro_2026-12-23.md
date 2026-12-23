# T80 eligibility arm + larger noise on MICRO (engineer 2026-12-23, dispatch 21:35 SUB3)
Screening only: MICRO = 393 flat queries (oldtown/P001 + hospital/P041), laptop GPU, LightGlue, K100, same map. 2 flights: no sign test, no verdict for the paper.

## Written before any number (kill lines from dispatch 2026-12-23T21:35)
Arms, in run order (tools/t80_elig_micro.py; only the picker sees the mask and the noise, map points and scoring use the true depth):
1. Eligibility arm `el0.3s<k>+nz0.05s<k>+dpp0.5`, k = 1, 2, 3: per (flight, frame) a random 30 % of the candidates with depth are hidden from the
   picker (depth reads as missing; draw seeded [1000 + k, crc32('<flight>/<frame>')], independent per frame), the other 70 % carry independent
   5 % depth noise (seed k); dpp0.5 spreads over the remaining candidates only.
   Matched control `el0.3s<k>+sd`: first K by score among the SAME remaining candidates, no spread (the control missing in the MegaDepth MVS-depth run).
2. `--seed` in kpbench.run (PnP RANSAC seed, tag s<k>): seed 0 must reproduce a stored row exactly, the same seed twice must be identical.
3. Structured error at r = 0.20: `nz0.2f+dpp0.5` (smooth field), `nz0.2b+dpp0.5` (per-frame scale bias), 1 run each.
4. Independent noise at r = 0.10: `nz0.1s<k>+dpp0.5`, k = 1, 2, 3 (seed 0 = the 21 Dec run, 99 fails).
Read: flat fails of 393 and rep5 per arm next to clean dpp0.5 90 / 0.3590, pixel DPP 109 / 0.2927, grid 115 / 0.3031, r 0.05 seed range 91-101.

KILL:
- Eligibility: mean over the 3 seeds of the eligibility arm >= 109 fails (pixel DPP), OR mean >= the mean of its own no-spread control
  -> the 3D gain needs dense valid depth; SUB4 states that limit and MVS-style sparse depth leaves the use case.
- r 0.20 structured: either arm >= 109 fails -> tolerance is quoted as r <= 0.05 only.
- r 0.10 seeds: any seed (0-3) reaches 109 -> same.
Not a kill, noted in advance: hiding 30 % at random is the mild form of sparse depth (MVS holes are spatially clustered, e.g. whole textureless
walls); a pass here does not clear clustered holes.

## Result (same evening, rows in results/eval/micro, summaries in t80_noise_micro_2026-12-23.json)
**Eligibility KILL MET on its first clause: with 30 % of the depth hidden, 3D DPP gives 110 / 120 / 114 flat fails (mean 114.7), above pixel DPP (109)
and level with grid (115). The second clause is NOT met: the same hidden set without spread gives 152 / 158 / 156 (mean 155.3), so the spread still
removes about 41 fails. Larger noise does not kill: r 0.20 structured 97 and 88, r 0.10 seeds 94-101, all below 109.**

| arm (MICRO, 393 flat, K100, LightGlue) | flat fails of 393 | flat fail % | rep5 |
|---|---|---|---|
| dpp0.5, clean depth (21 Dec) | 90 | 22.90 | 0.3590 |
| eligibility 70 % + r 0.05, dpp0.5, seed 1 / 2 / 3 | 110 / 120 / 114 | 27.99 / 30.53 / 29.01 | 0.3205 / 0.3200 / 0.3202 |
| eligibility arm, mean of 3 | 114.7 | 29.18 | 0.3202 |
| control: same 70 %, first K by score, no spread, seed 1 / 2 / 3 | 152 / 158 / 156 | 38.68 / 40.20 / 39.69 | 0.2907 / 0.2915 / 0.2903 |
| control, mean of 3 | 155.3 | 39.52 | 0.2908 |
| sd, all candidates with depth, clean (stored metrics row) | 134 | 34.10 | 0.3166 |
| nz0.2f+dpp0.5, smooth field, r 0.20 | 97 | 24.68 | 0.3561 |
| nz0.2b+dpp0.5, per-frame scale bias, r 0.20 | 88 | 22.39 | 0.3583 |
| nz0.1+dpp0.5, independent, r 0.10, seed 0 (21 Dec) / 1 / 2 / 3 | 99 / 101 / 94 / 101 | 25.19 / 25.70 / 23.92 / 25.70 | 0.3646 / 0.3647 / 0.3650 / 0.3642 |
| r 0.05 independent, 6 seeds (22 Dec) | 91-101, mean 95.5 | | 0.3631-0.3646 |
| dpp2d120a1, pixel DPP, all candidates (21 Dec) | 109 | 27.74 | 0.2927 |
| grid (21 Dec) | 115 | 29.26 | 0.3031 |

- Kill check. Eligibility: mean 114.7 >= 109 -> MET (clause 1); 114.7 < 155.3 -> clause 2 not met. r 0.20: 97, 88 < 109 -> not met.
  r 0.10: max of 4 seeds 101 < 109 -> not met.
- What the eligibility arm shows, in counts. Hiding 30 % of the candidates costs about the same with and without spread: dpp0.5 90 -> 114.7 (+24.7,
  of which about +5.5 is the 5 % noise, 22 Dec), sd 134 -> 155.3 (+21.3). The gain of spreading over taking the strongest is unchanged:
  44 fails with full depth (134 - 90), 40.7 with 70 % (155.3 - 114.7). Paired, arm vs its control: 54-59 frames rescued, 16-17 broken, every seed.
  So the loss is the eligibility itself (strong candidates removed from the pool), not a failure of the 3D spread on what is left.
- Consequence for the claim as registered: a picker that may only use the 70 % with depth (114.7) does not beat a pixel-space DPP that uses every
  candidate (109) and ties grid (115). The 3D lead (90 vs 109) needs depth at (nearly) every candidate. Per the kill line SUB4 states this limit;
  MVS-style sparse depth leaves the use case.
- Limits of this screen. (a) The hidden set is random per candidate, the mild form: MVS holes are clustered (whole textureless walls), not tested.
  (b) Pixel DPP 109 was run with all candidates; pixel DPP on the same 70 % was not run, so "3D vs pixel at equal eligibility" is open (one MICRO
  run each, not pre-registered today). (c) In kpbench every map point needs depth anyway, so hiding depth from the picker only is a picker-side
  mask. (d) 2 flights, 393 frames, the same frames as every earlier MICRO read; mean eligible candidates 1398 of about 2000, 0 frames below K,
  0 picks on hidden candidates.
- rep5 drops with the mask (0.359 -> 0.320, control 0.317 -> 0.291): fewer strong points are available; it does not move with noise size
  (r 0.10 0.3642-0.3650, r 0.20 structured 0.3561 / 0.3583).
- r 0.10 independent noise: mean of 4 seeds 98.75 vs 95.5 at r 0.05 (6 seeds) vs 90 clean: +3 frames for doubling the noise, inside the seed spread (7).

## `--seed` in kpbench.run (step 2)
- First version set cv2.setRNGSeed(k): seed 1 gave rows IDENTICAL to seed 0 on 530 of 530 queries (grid, hospital/P041). Direct test, OpenCV 4.13:
  on 40 hard synthetic PnP problems the result of solvePnPRansac changes with the cv2 seed on 0 and with the order of the correspondences on 36.
  solvePnPRansac samples from a fixed internal RNG, so the per-query `cv2.setRNGSeed(0)` in bench.pnp never did anything (runs are reproducible
  because the sampler is fixed, not because of that call). **The held item Qx-estdepth-vs-grid-3seed as written would have produced 3 identical runs.**
- Final version: seed k > 0 shuffles the correspondences with numpy default_rng(k) before RANSAC and maps the inlier indices back; seed 0 is the
  untouched path. Tag s<k> (or <tag>-s<k>); euler/run.sbatch turns a RUNS tag s<k> into --seed k, so the held submit line works unchanged.
- Checks (grid, hospital/P041, 530 queries, K100, LightGlue, laptop GPU, scratch results folder): seed 1 twice = identical rows and inlier lists;
  seed 0 after the change = seed 0 before (rows and inlier lists); seed 0 = the stored 21 Dec MICRO rows on the 153 shared queries;
  seed 1 vs seed 0: 379 rows differ in some digit, 6 pass/fail verdicts flip, fails 56 vs 56; seed 2: 374 rows, 6 flips, 54 vs 56.
  So PnP sampling alone moves about 1 % of verdicts on this flight; matches (n_match) are identical across seeds.

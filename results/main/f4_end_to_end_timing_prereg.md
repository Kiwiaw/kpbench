# F4 end-to-end time per frame: pre-registration (MAIN, 2026-11-29)

Written before any end-to-end time exists. Objection F4 (scout, 28 Nov): the published cost ratios count selection only
(dpp0.5 lazy path vs cube0.5 K100: 2.16x at K100, 25.5x at K400, both [P]; the 24 Nov second-method timing check FAILED, the two
methods differed by up to 1.43x). A reader pays for the whole frame, not for the picker alone.

End-to-end time = detect + select + match + pose for one query frame. Toy: 30 + 2 + 40 + 8 = 80 ms; a picker that needs
4 ms instead of 2 ms is 2x in selection but 82 / 80 = 1.025x end to end.

## Cost points (FRESH-1 flat frames, raco, lg, ap3p, map same)

| point | picker | K | flat fails of 2075 (committed) | selection-only ratio (committed, [P]) |
|---|---|---|---|---|
| 1 | cube0.5 | 100 | 95 | 1.00x |
| 2 | cube0.5 | 400 | 57 | 1.02x |
| 3 | dpp0.5 | 100 | 62 | 2.16x |
| 4 | dpp0.5 | 400 | 64 | 25.5x |

## Stages and what is inside each

- detect: RaCo forward pass + candidate extraction for the query image (image already in memory; disk read excluded). Identical for the 4 points, measured once per frame and added to each.
- select: the picker call f(u, v, s, z, K). cube0.5 = benchmark picker. dpp0.5 = the opt-in lazy path dpplazy0.5 (same picks, 0 of 3980 frames differ, results/main/t55_lazy_identity.md), because the committed 2.16x / 25.5x are lazy-path ratios. The unchanged benchmark picker dpp0.5 is timed as two extra rows (3b, 4b) and reported next to them, never mixed.
- match: LightGlue of the K picked query points against the retrieved keyframes, as bench.match_lightglue (descriptor gather included).
- pose: bench.pnp (ap3p RANSAC + refinement).
- GPU stages call torch.cuda.synchronize() inside the timed block. Retrieval and map building are per flight, not per frame, and are excluded (same for all points).

## Estimators (tools/f4_timing.py)

- One repeat = one pass over all frames. Repeat 0 is the warm-up and is dropped; 5 repeats are kept.
- A: median over repeats of (stage time summed over frames / frames).
- B: 20 % trimmed mean of the per-frame stage times pooled over the kept repeats.
- Reported: per stage and end to end (sum of the 4 stage estimates), per point, both estimators; ratios to point 1.

## Rules

1. Wrapper validity (today): the synthetic self-test must recover every planted stage time within 5 % and the planted ratios within 5 %, and must flag a planted slow-frame pattern as a disagreement. Fail -> F4 stays [P] and the table is printed as selection-only with that label.
2. Agreement: A and B within 20 % of each other on every stage and on each end-to-end ratio (points 2, 3, 4 over point 1). All agree -> the ratio is tagged [T] (2 estimators) and quoted as the A value with the B value in brackets. Any disagreement -> that ratio is [P] and is quoted as a range.
3. One machine for all 4 points, same session, points interleaved per repeat (1, 2, 3, 4, 1, 2, ...) so drift hits all points alike. Hardware line (CPU model, GPU model, torch + CUDA version, threads) is printed in the result note.
4. Frames: all flat FRESH-1 query frames of 3 flights fixed now, one per environment, the first in name order: factory_easy_P005, hospital_easy_P004, oldtown_easy_P000 (n reported; no frame dropped after timing).
5. No kill on the size of the ratio: this is a measurement. What it can change is wording only: 'DPP below the cap at no matched time' is already decided on selection-only time (results/main/equal_time_curve_2026-11-27.md); end to end the ratios can only shrink toward 1, and the note must say by how much.
6. No number from the wrapper leaves results/main/ before step 2 is complete and SUB2 has read it.

## Where step 2 can run

The laptop holds no flight images or poses (local_data cleanup), only cached candidates. detect, match and pose therefore need the Euler copy of FRESH-1 (VPN, GPU node, about 0.3 GPU-h). Step 2 is not a laptop step; it needs either VPN at the engineer session or an executor item. Until then the cost table stays selection-only and labelled so.

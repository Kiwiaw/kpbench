# FRESH-2 power with flight heterogeneity: what if hospital_easy/P006 is a fluke? (MAIN, T67, engineer 2026-11-30) [P]

Gist: without P006 the registered FRESH-2-only test (~2774 flat) has about **52 %** power if the -0.82 pt gap is real, and about **29 %** if only half of it is. The uncomputed "25-40 %" guess was the half-gap case; at the full no-P006 gap the kill (< 50 %) is **not met, but only by 2 pt**.

Command: `python tools/power_fresh2.py --reps 10000 --seed 0 --targets 2075,2774,4849 --drop hospital_easy_P006 --only fresh1,fresh1-noP006,pooled,pooled-noP006` (seed 1 repeat below).
Same simulator and test as results/main/power_fresh2.md (exact one-sided flight sign-flip, alpha 0.05, registered in fresh2_k100_endpoint_prereg.md); `--drop` only removes one flight from the source pool before resampling.
Check of the change: the with-P006 rows reproduce the 19-20 Nov table exactly (fresh1 75.0 / 89.0 / 52.8 / 69.4 / 49.0; pooled 74.8 / 85.4 / 62.1 / 74.4 / 45.8 / 55.4).

## Sources (from committed rows; counts = C43 PASS today)

| source | flights | flat | dpp0.5 - cube0.5 fails | pt | better / tie / worse |
|---|---|---|---|---|---|
| fresh1 | 13 | 2075 | -33 | -1.59 | 7 / 4 / 2 |
| fresh1 without P006 | 12 | 1838 | -15 | -0.82 | 6 / 4 / 2 |
| pooled (FRESH-1 + board) | 40 | 3888 | -68 | -1.75 | 17 / 19 / 4 |
| pooled without P006 | 39 | 3651 | -50 | -1.37 | 16 / 19 / 4 |

## Power in % (10000 sets per cell; seed 0, seed 1 in brackets)

| source | resampling | 2075 flat | 2774 flat | 4849 flat |
|---|---|---|---|---|
| fresh1 | two-stage | 52.8 | 69.4 | 93.2 |
| fresh1 | two-stage, gap x 0.5 | 35.3 | 49.0 | 75.3 |
| fresh1 without P006 | flights | 63.6 | 79.3 (80.4) | 97.6 (97.8) |
| fresh1 without P006 | two-stage | 38.8 | **52.1 (52.7)** | 78.3 (78.8) |
| fresh1 without P006 | two-stage, gap x 0.5 | 21.3 | **29.3 (29.6)** | 47.7 (48.2) |
| fresh1 without P006 | two-stage, gap x 0.0 | 2.2 | 3.3 (3.4) | 3.7 (3.5) |
| pooled without P006 | two-stage | 57.2 | 68.3 (68.1) | 88.6 (88.5) |
| pooled without P006 | two-stage, gap x 0.5 | 38.9 | 47.4 (48.0) | 68.0 (67.1) |
| pooled without P006 | two-stage, gap x 0.0 | 2.7 | 3.4 (3.2) | 3.6 (3.4) |

"two-stage" = drawn flights also get new frames (binomial redraw), the honest row; "flights" copies each flight's d exactly (optimistic). "gap x 0.0" rows are the simulator check (must reject <= 5 %: 2.2-3.7 %, OK).

## Read-out against the dispatch kill (power < 50 % at ~2774 flat, no-P006 scenario)

- Gap as seen without P006 (-0.82 pt): 52.1 / 52.7 % -> kill **not met**, margin 2 pt (Monte Carlo SE 0.5 pt, so the margin is real for this simulator, but it is a plug-in estimate on 12 flights, 8 with a nonzero d).
- Half of that gap: 29 % -> a coin flip at best; this is where the "25-40 %" guess sat.
- Range to quote for option A at 2774 flat: **29-69 %** (half the no-P006 gap ... full FRESH-1 gap), centre about 52 %.
- 4849 flat (FRESH-1 + FRESH-2 pooled) would give 78 % without P006, but the registered endpoint is FRESH-2 only.

Status [P] until the analyst second-method check (tools/power_fresh2_check.py style, tolerance 1.0 pt); nothing was run on FRESH-2.

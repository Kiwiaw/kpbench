# N17 pre-registration: does depth-awareness matter? pixel vs 3D uniformity (MAIN, dispatch 2026-12-02 13:10)

Written before any FRESH-2 value. Spec only: nothing is queued (FREEZE). Runs only inside a post-FREEZE job after Kinga's A/B answer.

## Why
SUB4 kill (2 Dec): the cap claim is out, so "Spend the Budget Off the Plane" needs depth-awareness shown at flight level.
The one existing number: FRESH-1 K100 flat fail, pixel DPP (dpp2d120a1) 119 vs 3D DPP (dpp0.5) 62 of 2075 queries,
d = +2.75 pt, frame CI [+1.08, +4.90], flight sign 3 / 5 / 5 (worse / tie / better), flight p 0.195
(results/main/dpp2d_cluster_ci_2026-11-10.md). Frames are strong, flights are not: one or two flights could carry it.

## Design
- Split: FRESH-2 pool (42 never-run flights, flat estimate 3146 [2640, 3865], results/main/fresh2_extension_candidates.md), P006-type outlier rule as in results/main/fresh2_power_p006.md. Unit of independence = flight.
- Common settings: raco, lg, ap3p, map same, K100, kpbench.run only. Flat = plane_frac >= 0.85; fail = > 2 deg or > 25 cm.
- Primary pair P1: dpp2d120a1 (pixel DPP) vs dpp0.5 (3D DPP). d1 = fail(pixel) - fail(3D), in pt.
- Secondary pair P2: grid (pixel grid) vs cube0.5 (3D cap). d2 likewise. Runs only if budget allows after P1.
- Dose-response (descriptive, P1 only): d1 in plane_frac bins [0.85, 0.90), [0.90, 0.95), [0.95, 1.0], with n per bin.
- Random floor: n15_random K100 (frozen arm, results/sub3/n15_arms_frozen.json) if post-FREEZE item 2 runs; read beside, not a test.

## Pre-registered read (P1; P2 identical with d2)
- Statistic: pooled flat fail difference, paired flight block bootstrap (10000 resamples, seed 0), 95 % CI; flight sign test on per-flight d (ties = |d| < 0.5 pt dropped).
- DEPTH MATTERS: CI lower > 0 AND sign test p < 0.05 (one-sided, pixel worse).
- KILL ("diversity", depth dropped from the title for good): point d1 < +1.0 pt (under ~1/3 of the FRESH-1 +2.75), or CI upper < +1.0.
- Anything else: INCONCLUSIVE, the title stays the benchmark title.
- Two pairs -> Holm over P1, P2 when both run. No held-out shot follows from this (it is not a gate).

## Kill check on existing rows (dispatch condition)
The kill threshold (+1.0 pt) and the read are computable on FRESH-1 rows today (2075 flat, d1 = +2.75, would not be killed);
this is the anchor, not evidence: FRESH-1 is spent and FRESH-2 is the test.

## Cost [P]
About 0.15 GPU-h per 1000 queries per arm (board 2.8 GPU-h / 18571 queries); FRESH-2 27439 queries -> ~4.1 GPU-h per arm.
P1 = 8.3, P1 + P2 = 16.5 GPU-h > 12 cap: P1 first; P2 only with a raised budget or on a flight subset fixed before running.

# N15 layout control for the K400 rep5 line: pre-registration (SUB3, 2026-11-29)

Written before any control number exists. Source of the objection: scout N15 (lit_scan 2026-11-28 / 29): count and layout alone can move
repeatability, so the K400 rep5 gap of dpp0.5 over cube0.5 (+0.106, 0.3518 vs 0.2455, n 2063, FRESH-1 flat, [P]) may be a layout artefact.

rep5 = share of a frame's picks that are detected again within 5 px in the next frames (bench column). Toy: 100 picks, 35 found again -> 0.35.

## Arms (same detector pool = the frame's RaCo candidates with depth, same K, lg, ap3p, map same)

| arm | name in tools/n15_layout_controls.py | rule | uses scores |
|---|---|---|---|
| random | `n15_random` | K candidates drawn uniformly without replacement | no |
| random-spread | `n15_rspread` | the cap's own grid (0.5 m cubes, as cube0.5); cubes served in random order, round robin, random member per cube | no |
| reference | cube0.5, dpp0.5 | committed rows, not rerun | yes |

Both controls draw from one generator seeded by `pickers.frame_seed` (same frame -> same picks). K100 and K400 are both run; K400 is the endpoint.

## Statistics (FRESH-1 flat frames, 13 flights, frames with rep5 in every arm compared)

1. G_layout = rep5(random-spread) - rep5(random), K400. Interval: paired 20-frame block bootstrap (kpbench.stats.paired_diff, 10000 draws, seed 0) and flight-cluster bootstrap.
2. G_claim = rep5(dpp0.5) - rep5(cube0.5), K400 = +0.1063 (committed), recomputed on the common frames.
3. Descriptive only: kappa = (rep5 - rep5_random-spread) / (1 - rep5_random-spread) per flight for dpp0.5 and cube0.5 (chance-corrected form, scout arm 3); K100 versions of 1 and 2.

## Rule (one read, no second look)

- KILL (rep5 line dropped as a layout artefact): G_claim <= G_layout, read as: the block-bootstrap interval of (G_claim - G_layout) on the common frames includes 0 or lies below it.
- KEEP: that interval lies above 0 AND dpp0.5 kappa > cube0.5 kappa in >= 10 of 13 flights.
- Whatever the outcome the line stays [P] until SUB2 re-derives it by a second method; no MAIN gate candidate follows from rep5.
- Sign caveat fixed now: G_layout may be negative (spreading score-blind picks can lower rep5). Then KILL is not met by that term alone, the note must say that spread does not explain the gap, and the remaining explanation to test is score rank (dpp0.5 may keep stronger points than a per-cube cap at K400). That is a new question, not part of this read.

## Validity before the read

n flat 2063 minus frames without rep5 in a control arm (report n), 13 flights, K and config as above, cube0.5 and dpp0.5 pooled values reproduce 0.2455 / 0.3518 on their own frames, both controls pass the fill check on every frame (K distinct indices with depth).

## Today (laptop, 0 GPU-h)

Synthetic self-test (uniform keypoints on a plane: random-spread must have a larger mean nearest-neighbour distance than random at the same K, and both return K distinct picks) and one MICRO run to prove execution. MICRO numbers are not evidence and are not quoted outside results/sub3/n15_controls_smoke.md. The FRESH-1 run needs Euler (VPN) and an owner lift of the FREEZE; no queue item is written today.

Addendum 2026-11-29 (same day, no rule changed): the laptop MICRO flight folder is gone, so the execution proof ran at picker level on the cached MICRO candidates (results/sub3/n15_controls_smoke.md); the end-to-end run of the two controls happens first on Euler.

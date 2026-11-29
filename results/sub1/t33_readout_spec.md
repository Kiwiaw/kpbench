# T33 / T59 read-out: column spec (SUB1 tooling, 2026-11-29)

One script, tools/t33_readout.py, reads a picks + inliers dump (kpbench.run --save-picks --save-inliers) for both tickets.
Tooling only: no SUB1 metric is reopened, no value from real poses exists yet. Rules stay in the two preregs
(results/sub1/onplane_readout_prereg_2026-11-26.md for T33, results/sub3/mediation_prereg_2026-11-26.md for T59).

## Input (per flight file <flight>.json.gz of a run)

| key | content |
|---|---|
| rows | bench rows: flight, q, err_cm, rot_deg, n_sel, n_match, n_inl, rep1, rep5, rep10 |
| picks | {q: [[u, v], ...]} pixel of every pick |
| onplane | {q: [on-plane share, picks with depth, plane share of the fit, labels, depths, inlier pick indices]} (6th field only with --save-inliers; None = no pose) |

## Columns per flat query (plane_frac >= 0.85)

| column | definition | toy |
|---|---|---|
| fail | no pose, or > 25 cm, or > 2 deg | 30 cm -> 1 |
| off | off-plane share of the picks with depth (kpbench.pickarms.query_fields) | 100 picks, 20 off the plane -> 0.20 |
| dspan | (q90 - q10) / q50 of the pick depths | 10 / 15 / 30 m -> 1.33 |
| n_inl | PnP inlier count (row) | 40 |
| spread | convex-hull area of the inlier pixels / image area (640 x 480) | inliers on the corners of the left half -> 0.50 |

## Per arm

Mean per flight, then mean over flights (flight = unit), for off, dspan, n_inl, spread; flat fail %; counts dropped per column.
Intervals and tests are not in this script: T33 contrasts use kpbench.pickarms / kpbench.stats as pre-registered.

## T59 binning

n_inl bins [6, 15), [15, 30), [30, 60), [60, inf); queries with < 6 inliers or no pose are dropped and counted. Inside a bin:
split at the bin median of spread; d = weighted mean over bins of fail % (low spread) - fail % (high spread), weight = bin size.
d > 0: wider inlier spread fails less at the same inlier count. The flight-cluster bootstrap of d is run at the read, per the prereg.
Note for the read: the T59 prereg names arms dpp0.5, cube0.5, grid, sd on the 31 board flights; the T59 item spec of 27 Nov
dumps dpp0.5, cube0.5, dpp2d120a1 on FRESH-1. That mismatch must be settled in the prereg (dated addendum) before the dump is read.

## Checked today (results/sub1/t33_readout_selftest.md)

- Synthetic dump, planted values: off 0.20 / 0.40, spread 0.375 / 0.600, n_inl 40, dspan 0.80 read back exactly; T59 d planted +20 / 0 pt read +20.05 / +1.50 pt (4000 queries per arm, 3 pt tolerance).
- Format check on one hospital/P041 dump (dpp0.5 K100 lg, placeholder poses): 530 queries read, off and dspan on 530, spread on 524 of 524 queries with >= 6 inliers, 4 of 4 T59 bins filled, 6 dropped. Counts only; placeholder poses make every value meaningless, none is printed.
- Dispatch kill (planted values not recovered, or dump lacks per-pick depth / on-plane fields): NOT met.

# T8 step 1: power spec + objection 2 pre-registration (MAIN, engineer 2026-12-09, dispatch 2026-12-09T13:15)

No compute, no download, no new row read. Counts from splits.json flat_counts, results/gates/FRESH_set.json, the 9 Dec power note
(keypoint-gap-agent results/main/power_note_2026-12-09.md) and results/main/fresh2_extension_candidates.md.

## Gist
- Objection 2 ("barely significant"): board 1813 + FRESH-1 2075 = **3888 flat = 2.14x** of 1813, no download, no held-out one-shot.
  dpp0.5, cube0.5 and sd already have FRESH-1 K100 rows; **grid has none** -> one Euler arm (grid K100, 13 FRESH-1 flights).
- DEV gate power (T8 proper): no committed split fixes it. DEV + FRESH-1 = 3011 flat (3.2x of 936), but FRESH-1 is easy
  (dpp0.5 2.99 % vs DEV 14.42 %), so the 10 % relative guard shrinks with the pool: detectable 0.93 pt > guard 0.65 pt [P].
  -> gate-power kill met for committed data; the only same-difficulty source is the FRESH-2 pool (42 flights, ~3146 flat est.), which needs a download.

## Flat frames per split (committed)
| split | flights (with flat) | flat | dpp0.5 flat fail | status |
|---|---|---|---|---|
| DEV | 12 | 936 | 14.42 % (gate base) | tuned on; gates |
| HELD_OUT | 19 | 877 | - | one shot per picker, spent for the 4 board rules |
| board = DEV + HELD_OUT | 31 (27) | 1813 | 192 = 10.6 % | published |
| FRESH-1 | 14 (13) | 2075 | 62 = 2.99 % | read: dpp0.5 vs cube0.5 62 / 95, cube0.5 vs sd gate |
| FRESH-2 pool | 42 | est. 2774, calibrated 3146 [2640, 3865] | - | never run; frames not on disk (download) |

## Why pooling FRESH-1 does not fix the DEV gate (toy numbers)
- Half-width of a paired flat diff scales like 1/sqrt(n). DEV: 1.48 pt at 936; FRESH-1: 0.67 pt at 2075 (power note medians).
- Pooled DEV + FRESH-1 (frame-weighted): sqrt((1.48*936)^2 + (0.67*2075)^2) / 3011 = 1962 / 3011 = **0.65 pt** half-width.
- Guard = 10 % of pooled base: (135 + 62) / 3011 = 6.54 % -> **0.65 pt**. Detectable at 80 % power = 1.43 x 0.65 = **0.93 pt > 0.65**.
- Catch: easy frames add n but lower the base, so a relative guard never gets reachable from easy flights. [P]: approximation from
  medians, not a resample of the rows; SUB2 may recompute.
- Needed for DEV-like frames: half-width <= 1.44 / 1.43 = 1.01 pt -> (1.48 / 1.01)^2 = 2.15x DEV = ~2010 flat at ~14 % base.

## Pre-registration: objection 2 rerun (written before any grid FRESH-1 row exists)
- Question: does dpp0.5 < grid on flat fail hold on ~2x the board's flat frames?
- Set: board 31 flights (1813 flat, rows committed) + FRESH-1 13 flights with flat (2075 flat). Unit = flight (40 flights with flat).
- Arms: only the 4 fixed rules dpp0.5, cube0.5, grid, sd, K100, lg, map same. No method search, no new picker, no tuning.
- New rows: grid K100 on FRESH-1 only (the other 3 exist: raco_{dpp0.5,cube0.5,sd}_K100_same_lg_g-*-fresh). dpp0.5 FRESH-1 rows =
  raco_dpp0.5_K100_same_lg_g-dpp0.317a1.6-fresh (identity of the dpp0.5 FRESH-1 copies to be checked by SUB2 before the read).
- Primary read (one): pooled flat fail dpp0.5 vs grid, paired by query, flight-cluster bootstrap 10000 (seed 0), 95 % CI of grid - dpp0.5 in pt;
  plus exact flight sign test (zeros dropped). Fail rule = stats.fail_flags (unchanged).
- Kill: CI lower bound <= 0 -> "dpp0.5 beats grid" is not claimed beyond the board; ed. 44 says so.
- Pass: lower bound > 0 -> objection 2 answered with the pooled number; per-split (board / FRESH-1) shown side by side, no re-read.
- Secondary (descriptive, already partly read, no verdict): dpp0.5 vs cube0.5 and vs sd on the same pool; FRESH-1 parts of these are known
  (62 vs 95 of 2075 for cube0.5), stated as such.
- Not allowed: dropping flights (P006 included as is), changing K, matcher, fail rule or the flight set after the grid rows land.

## Euler items for decision.md (nothing queued)
1. N-obj2: grid K100 on FRESH-1 (13 flights, 13440 queries), one arm, same command as the FRESH-1 gate arms, tag g-grid-fresh. Cost = one FRESH-1 arm. Needs Kinga's yes + VPN.
2. T8 gate power (only route): FRESH-2 pool download (42 flights, same 3 environments) + flat labels; base rate unknown, likely easy like FRESH-1 (then the same 10 % relative-guard catch applies). Separate yes (download).

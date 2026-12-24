# T75 pool-matched SSC on MICRO (engineer 2026-12-24, dispatch 17:20 MAIN)
Screening only: MICRO = 393 flat queries (oldtown/P001 + hospital/P041), laptop GPU, LightGlue, K100, same map. Not a board result.

## Written before any number
Why: the registered SSC arm (`ssc` = pool 2000) takes points at mean candidate rank 539 vs grid 85 (23 Dec check), so its loss mixes
"square covering" with "weak points". A pool-matched arm separates the two.
Pool rule (uses no pose result): on the 20 MICRO frames of results/main/t75_ssc_check_2026-12-23.md compute the mean candidate rank of the
picks of `ssc1p<P>` for P in {200, 300, 400, 600, 800}; take the P whose mean rank is closest to grid's on the same frames (85); tie -> the
larger pool. P is written below BEFORE any fail count exists (tools/t75_ssc_pool.py rank).
Then run `ssc1p<P>` and `ssc1p2000` (= the registered arm) on MICRO: flat fails of 393, rep5, hull share, next to grid 115, pixel DPP 109,
dpp0.5 90.

KILL: ssc1p<P> > 115 flat fails of 393 -> no board arm; the MICRO pair is a screening footnote ("SSC loses to grid at matched pool too").
ssc1p<P> <= 115 -> one informational arm is added to the held item Qx-n19-board (outside the read-out rule; registered arm `ssc` and its
kill, ssc <= 210 of 1813, unchanged).

## Pool fixed (before any fail count; tools/t75_ssc_pool.py rank, CPU, the 20 frames of the 23 Dec check)
| picker | mean candidate rank of the picks | mean hull share |
|---|---|---|
| grid | 85.2 | 0.774 |
| ssc1p200 | 83.4 | 0.741 |
| ssc1p300 | 115.0 | 0.778 |
| ssc1p400 | 141.7 | 0.799 |
| ssc1p600 | 196.5 | 0.823 |
| ssc1p800 | 254.1 | 0.848 |
| ssc1p2000 (registered arm) | 538.6 | 0.912 |

**P = 200** (|83.4 - 85.2| = 1.8, next ssc1p300 at 29.8). Note: at pool 200 SSC keeps 100 of the 200 strongest with depth, so it has little
room to spread (hull 0.741 < grid 0.774); matching grid's hull share instead would have given P = 300. The rule was rank, so P = 200.

## Result (tools/t75_ssc_pool.py run 200; MICRO 393 flat, K100, LightGlue, laptop; screening, single source)
**KILL MET: pool-matched SSC (ssc1p200) fails on 134 of 393 flat frames, above grid's 115 -> no board arm. At pool 200 SSC is level with
taking the strongest (sd 134). The registered arm (pool 2000) fails on 119, close to grid.**

| picker | flat fails of 393 | flat fail % | rep5 | mean candidate rank of the picks (479 frames) | mean hull share |
|---|---|---|---|---|---|
| dpp0.5 (21 Dec) | 90 | 22.90 | 0.3590 | | |
| pixel DPP dpp2d120a1 (21 Dec) | 109 | 27.74 | 0.2927 | | |
| grid (21 Dec) | 115 | 29.26 | 0.3031 | 85 (20 frames) | 0.774 (20 frames) |
| **ssc1p2000** = registered arm `ssc` | **119** | 30.28 | 0.1900 | 518.1 | 0.902 |
| **ssc1p200**, pool matched by rank | **134** | 34.10 | 0.2795 | 84.4 | 0.730 |
| sd, strongest 100 (stored row) | 134 | 34.10 | 0.3166 | | |

- Kill check: ssc1p200 134 > 115 -> MET. No informational arm is added to Qx-n19-board; the registered arm `ssc` and its kill
  (ssc <= 210 of 1813) are unchanged. Footnote for the paper notes: "SSC loses to grid at matched pool too" (MICRO, screening).
- What the pair shows: square covering needs a deep pool to spread. With the 200 strongest it keeps the same strength as grid (rank 84 vs
  85) but covers less (hull 0.730 vs 0.774) and fails like the strongest-100 rule (134 = 134). With 2000 it spreads wide (hull 0.902),
  takes weak points (rank 518, rep5 0.190) and still lands 4 frames from grid (119 vs 115, inside the 10-frame MICRO seed spread).
  So on MICRO the registered SSC arm is about as good as grid, not a clear loser: the board kill "ssc <= 210 of 1813" (dpp0.5 192,
  grid 247) is a live risk, in line with DEV smoke 19.4 % being a 6-trial tune, not this arm.
- Limits: 2 flights, 393 frames, one run each; grid's rank / hull are from the 20 check frames, SSC's from all 479 picked frames.

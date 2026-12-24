# T80 equal-eligibility, fill and clustered-hole arms on MICRO (engineer 2026-12-24, dispatch 17:20 SUB3)
Post hoc screening only: MICRO = 393 flat queries (oldtown/P001 + hospital/P041), laptop GPU, LightGlue, K100, same map, r 0.05.
2 flights: no sign test, no verdict for the paper. No arm here can reverse the 23 Dec eligibility kill (114.7 >= 109).

## Written before any number (kill lines from dispatch 2026-12-24T17:20)
Arms, in run order (tools/t80_elig2_micro.py; only the picker sees the mask, the noise and the filled depth; map points and scoring use the true depth).
Hidden sets 1, 2, 3 = the 23 Dec draws (seed [1000 + k, crc32('<flight>/<frame>')], 30 % of the candidates with depth).
1. Equal-eligibility comparator `el0.3s<k>+dpp2d120a1`, k = 1, 2, 3: pixel DPP over the SAME remaining 70 % (pixel DPP uses depth only as
   an eligibility flag, so no depth noise applies). If time: `el0.3s<k>+grid` on the same 70 %.
2. Fill arm `fl0.3s<k>+nz0.05s<k>+dpp0.5`, k = 1, 2, 3: every candidate stays eligible; a hidden candidate's depth is replaced by the depth of
   the nearest candidate in the image (pixel distance) that kept its depth; then the same 5 % noise as the 23 Dec arm on all depths; dpp0.5.
3. Clustered holes `cl0.3s1+nz0.05s1+dpp0.5` and its no-spread control `cl0.3s1+sd`, 1 hidden set: the image is cut into an 8 x 6 grid of
   equal blocks (80 x 80 px on 640 x 480); blocks are taken in a random order (seed [2000 + k, crc32('<flight>/<frame>')]) and every candidate
   with depth inside a taken block is hidden, until the hidden share of the candidates with depth is >= 30 % (whole blocks, so the share lands
   at or just above 30 %; the realised mean / min / max share is reported).
Read: flat fails of 393, rep5 and mean candidate rank of the picks, next to clean dpp0.5 90, clean sd 134, pixel DPP (all candidates) 109,
grid 115, random-hole dpp0.5 110 / 120 / 114 (mean 114.7) and control 152 / 158 / 156 (mean 155.3).

KILL:
- Pixel DPP on the same 70 % (mean of 3) <= 114.7 -> the 3D-vs-pixel lead (90 vs 109) does not survive missing depth; tier 2 is quoted for
  full depth coverage only.
- Fill arm mean >= 109 -> no cheap repair; sparse depth stays out of the use case.
- Clustered-hole dpp0.5 >= its no-spread control -> clause 2 met under realistic holes; the MVS-depth rows -4.00 / +15.50 are deleted
  without waiting for Euler.
- Differences under 10 frames between single hidden sets are not read (seed spread 10 frames). A passing arm changes wording only; a
  pre-registered board run is owed before any claim.

## Result (same evening; rows in results/eval/micro, summaries in t80_eligibility_micro_2026-12-24.json; post hoc screening, single source)
**No kill line is met. With the same 70 % of candidates, pixel DPP fails on 121.7 frames against 114.7 for 3D DPP (7 frames, inside the 10-frame
seed spread: no lead shown, no loss shown). Filling the hidden depths from the nearest neighbour brings 3D DPP back to 95 / 95 / 95 (noise-only
level 95.5, clean 90). Clustered holes hurt more than random ones (129 vs 110) but the spread still beats its no-spread control (129 vs 167).**

Wrapper check first: the new runner reproduces the 23 Dec row `el0.3s1+sd` exactly (152 fails, rep5 0.2907; check file not kept).

| arm (MICRO, 393 flat, K100, LightGlue) | flat fails of 393 | flat fail % | rep5 | mean candidate rank of the picks | hidden share, mean (min-max) |
|---|---|---|---|---|---|
| dpp0.5, clean, all candidates (21 Dec) | 90 | 22.90 | 0.3590 | | 0 |
| sd, clean, all candidates | 134 | 34.10 | 0.3166 | | 0 |
| pixel DPP dpp2d120a1, all candidates (21 Dec) | 109 | 27.74 | 0.2927 | | 0 |
| grid, all candidates (21 Dec) | 115 | 29.26 | 0.3031 | | 0 |
| 23 Dec: 70 % + r 0.05, dpp0.5, set 1 / 2 / 3 | 110 / 120 / 114, mean 114.7 | 29.18 | 0.3202 | | 30.0 % |
| 23 Dec: same 70 %, sd (no spread) | 152 / 158 / 156, mean 155.3 | 39.52 | 0.2908 | 70.9 (set 1) | 30.0 % |
| **1. same 70 %, pixel DPP**, set 1 / 2 / 3 | **117 / 127 / 121, mean 121.7** | 30.96 | 0.2595 / 0.2602 / 0.2581 | 183.6 / 184.0 / 184.7 | 30.0 % (26.7-33.4) |
| 1b. same 70 %, grid, set 1 / 2 / 3 | 140 / 144 / 130, mean 138.0 | 35.11 | 0.2691 / 0.2706 / 0.2666 | 130.5 / 130.9 / 131.4 | 30.0 % |
| **2. fill**: all candidates, hidden depth = nearest kept neighbour, + r 0.05, dpp0.5, set 1 / 2 / 3 | **95 / 95 / 95** | 24.17 | 0.3639 / 0.3646 / 0.3633 | 113.4 / 113.4 / 113.2 | 30.0 % filled |
| **3. clustered holes** (8 x 6 blocks) + r 0.05, dpp0.5, set 1 | **129** | 32.82 | 0.3189 | 177.9 | 31.4 % (30.0-37.0) |
| 3. clustered holes, sd (no spread), set 1 | 167 | 42.49 | 0.2941 | 75.5 | 31.4 % |

Checks: 479 frames picked per run; 0 frames with fewer than K eligible candidates; 0 picks on hidden candidates in the masked arms; in the
fill arm 30.0 of the 100 picks per frame sit on candidates whose depth was filled (14392 / 14628 / 14760 picks over 479 frames).

Kill check:
- Pixel DPP on the same 70 %: mean 121.7 > 114.7 -> NOT MET. The gap is 7.0 frames (set by set: 7, 7, 7), under the 10-frame seed spread, so
  it is not read as a lead either: at equal eligibility 3D and pixel DPP are not separated on MICRO. Both lose about the same to the mask:
  3D DPP 90 -> 114.7 (+24.7, about +5.5 of it noise), pixel DPP 109 -> 121.7 (+12.7), grid 115 -> 138.0 (+23.0), sd 134 -> 155.3 (+21.3).
- Fill arm: mean 95.0 < 109 -> NOT MET. With every candidate kept eligible and a neighbour's depth in the holes, 3D DPP is at the
  noise-only level (95.5, 22 Dec, 6 seeds) and 19.7 frames below the eligibility arm.
- Clustered holes: 129 < 167 -> NOT MET (clause 2 not met under block holes; the MVS-depth rows are not deleted on this ground).
  Block holes cost 3D DPP 39 frames (90 -> 129) against 24.7 for random holes, and 129 is above pixel DPP with all candidates (109) and
  grid with all candidates (115). One hidden set: differences under 10 frames are not read; 129 vs 110-120 is 9-19 frames.

What it says, in plain words:
- The 23 Dec kill (114.7 >= 109) compared 3D DPP on 70 % with pixel DPP on 100 %. On the same 70 % pixel DPP is at 121.7, so the loss is
  the missing candidates, for every picker; it is not a weakness special to 3D spreading.
- The 3D rule does not need a measured depth at every candidate to SELECT: a neighbour's depth is enough (95). This is the selection side
  only (see limit a).
- Holes in blocks are worse than scattered holes, with or without spread.

Limits:
- (a) The fill arm picks 30 % of its points on candidates whose true depth the benchmark still uses for the map points (kpbench puts a map
  point at every pick with true depth). In a real sparse-depth pipeline those picks have no 3D point. So 95 is an upper bound for "fill and
  select"; the honest reading is "selection tolerates filled depth", not "sparse depth is repaired". A map-side mask is not built.
- (b) Post hoc, MICRO, 2 flights, 393 frames, the same frames as every earlier MICRO read; clustered arm = 1 hidden set, 8 x 6 blocks chosen
  by hand before the run; all arms single-source until a SUB2 recount.
- (c) Nothing here reverses the 23 Dec kill as registered; a pre-registered board run is owed before any claim.
- (d) rep5: pixel DPP on 70 % 0.259 (0.293 with all), 3D DPP 0.320, fill 0.364, clustered 0.319.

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

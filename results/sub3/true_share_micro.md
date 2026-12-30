# T102 follow-up: true-match share per rule, MICRO, 30 Dec 2026: SCREENING

Rule fixed first: results/main/kill_lines_2026-12-30.md. Script: `python tools/eng_2026-12-30.py gtrows`, then `trueshare`.
MICRO = 393 flat queries, 2 flights, RaCo, LightGlue, K100, laptop GPU. Two flights = screening, no verdict; diff not reviewed.
Deviation from the dispatch text ("CPU only, stored matches"): the true-match field existed only for dpp0.5 and grid, so cube0.5
and score ranking were run again with --save-gt (4 runs, 5.6 min GPU). Their flat-fail counts equal the stored rows (101 / 173, 143 / 195).

True match = match whose map point lands within 3 px of the matched pixel under the TRUE pose. True share = true matches /
returned matches of the frame. Toy: 100 picks, 70 matched, 35 within 3 px -> 35 true matches, share 0.50.

| setting | rule | flat fails | median matches | median true matches | mean true | median true share | frames with < 12 true | fails among them |
|---|---|---|---|---|---|---|---|---|
| retrieval top 10 | dpp0.5 | 92 | 74 | **39** | 37.3 | **0.54** | 98 | 80 |
| retrieval top 10 | cube0.5 | 101 | 67 | 28 | 31.1 | 0.47 | 104 | 86 |
| retrieval top 10 | grid | 123 | 72 | 28 | 29.0 | 0.42 | 121 | 101 |
| retrieval top 10 | score ranking | 143 | 75 | 28 | 31.1 | 0.43 | 127 | 111 |
| 4 past keyframes | dpp0.5 | 169 | 47 | **18** | 24.9 | **0.43** | 170 | 159 |
| 4 past keyframes | cube0.5 | 173 | 39 | 13 | 20.2 | 0.40 | 188 | 162 |
| 4 past keyframes | grid | 187 | 44 | 12 | 19.9 | 0.34 | 191 | 171 |
| 4 past keyframes | score ranking | 195 | 44 | 13 | 22.3 | 0.36 | 189 | 171 |

Paired differences over the 393 frames (20-frame blocks, 10000 draws):

| setting | pair | true share, mean difference [95 %] | per flight (hospital P041 / old town P001) | true matches per frame [95 %] | per flight |
|---|---|---|---|---|---|
| retrieval top 10 | dpp0.5 - cube0.5 | **+0.042 [+0.020,+0.063]** | +0.047 / +0.038 | +6.2 [+4.9,+7.6] | +7.2 / +5.6 |
| retrieval top 10 | dpp0.5 - grid | +0.076 [+0.045,+0.105] | +0.040 / +0.098 | +8.3 [+5.5,+11.2] | +5.9 / +9.8 |
| 4 past keyframes | dpp0.5 - cube0.5 | +0.029 [+0.012,+0.046] | +0.026 / +0.031 | +4.7 [+3.5,+6.0] | +4.8 / +4.6 |
| 4 past keyframes | dpp0.5 - grid | +0.045 [+0.009,+0.077] | +0.032 / +0.053 | +5.1 [+2.3,+7.8] | +3.8 / +5.9 |

KILL NOT MET: the interval of dpp0.5 - cube0.5 (retrieval top 10) excludes 0 and both flights have the same sign.
dpp0.5's picks give more matches that agree with the true pose (about 6 more per frame than cube0.5, 8 more than grid) at
about the same number of returned matches, and fewer frames fall under 12 true matches (98 vs 104 / 121 / 127). The fail order of
the four rules follows the count of frames with < 12 true matches in both settings except cube0.5 vs score ranking in past4 (188 vs 189).

Fail rate split by the frame's on-plane share of the picks (above / at or below the rule's own median):

| setting | rule | median on-plane share | fails above the median | fails at or below |
|---|---|---|---|---|
| retrieval top 10 | dpp0.5 | 0.87 | 69 of 195 (35 %) | 23 of 198 (12 %) |
| retrieval top 10 | cube0.5 | 0.82 | 69 of 188 (37 %) | 32 of 205 (16 %) |
| retrieval top 10 | grid | 0.95 | 89 of 184 (48 %) | 34 of 209 (16 %) |
| retrieval top 10 | score ranking | 0.96 | 105 of 187 (56 %) | 38 of 206 (18 %) |
| 4 past keyframes | dpp0.5 | 0.87 | 107 of 195 (55 %) | 62 of 198 (31 %) |
| 4 past keyframes | cube0.5 | 0.82 | 98 of 188 (52 %) | 75 of 205 (37 %) |
| 4 past keyframes | grid | 0.95 | 117 of 184 (62 %) | 70 of 209 (33 %) |
| 4 past keyframes | score ranking | 0.96 | 129 of 187 (69 %) | 66 of 206 (32 %) |

Under every rule the frames whose picks sit mostly on the plane fail 2 to 3 times as often. This split is across frames
(a flatter frame has both more on-plane picks and fewer matchable points), so it describes where the fails are, not a cause.

## Reading (screening)
- A mechanism sentence is allowed at screening level: "depth-aware spreading returns more correct matches per frame at the same
  budget (+6 vs cubes, +8 vs grid of about 70 returned), so fewer frames starve". It is a 2-flight MICRO statement until the same
  field exists on the board flights (needs Euler rows with --save-gt).
- It fits the MAIN probe of today: the frames nobody solves are short of correct matches or drown them; the rule changes how
  many frames sit just above that line.
- Recount: 258 of 258 session counts agree (tools/recount_2026-12-30.py; fails, median true matches, frames and fails under 12).
  The paired intervals are one script.

# E2 threshold sweep (objection 25), MICRO, 29 Dec 2026: SCREENING

Rule fixed first: results/main/kill_lines_2026-12-29.md. Script: `python tools/eng_2026-12-29.py sweep` (stored K100 rows, no re-matching).
MICRO = 393 flat queries, 2 flights (oldtown/P001, hospital/P041), RaCo, LightGlue. Two flights = screening, no verdict.

A frame fails when it has no pose, or the rotation error is above the first number, or the camera-centre error is above the second.
Toy: error 1.4 deg / 30 cm -> fails at 2 deg / 25 cm, passes at 2 deg / 50 cm.

Flat fails of 393 (audited threshold = 2 deg / 25 cm):

| setting | rule | 2 deg / 5 cm | 1 / 10 | 2 / 10 | 1 / 25 | **2 / 25** | 2 / 50 | 5 / 25 | 5 / 50 | 10 deg / 5 m |
|---|---|---|---|---|---|---|---|---|---|---|
| retrieval top 10 | dpp0.5 | 108 | 98 | 94 | 96 | **92** | 91 | 91 | 90 | 45 |
| retrieval top 10 | cube0.5 | 119 | 112 | 109 | 104 | **101** | 100 | 97 | 96 | 57 |
| retrieval top 10 | grid | 128 | 127 | 124 | 126 | **123** | 122 | 122 | 121 | 73 |
| retrieval top 10 | ssc | 134 | 136 | 130 | 133 | **127** | 127 | 126 | 126 | 95 |
| retrieval top 10 | score ranking (sd) | 150 | 149 | 146 | 146 | **143** | 141 | 141 | 139 | 91 |
| 4 past keyframes | dpp0.5 | 192 | 182 | 179 | 173 | **169** | 167 | 166 | 164 | 100 |
| 4 past keyframes | cube0.5 | 208 | 194 | 187 | 182 | **173** | 168 | 172 | 167 | 121 |
| 4 past keyframes | grid | 196 | 194 | 192 | 189 | **187** | 185 | 184 | 180 | 114 |
| 4 past keyframes | ssc | 215 | 214 | 209 | 210 | **204** | 204 | 198 | 198 | 151 |
| 4 past keyframes | score ranking (sd) | 224 | 205 | 202 | 198 | **195** | 194 | 193 | 190 | 127 |

KILL NOT MET: dpp0.5 < grid < score ranking at 9 of 9 thresholds in both settings (18 of 18 cells). Objection 25 answered at screening level.

Not part of the registered order, printed so nobody over-reads the table:
- cube0.5 vs grid is NOT stable in the 4-past-keyframes setting: 208 vs 196 at 2 deg / 5 cm, tie 194 / 194 at 1 deg / 10 cm, 121 vs 114 at 10 deg / 5 m.
- ssc is at or above score ranking in every past-4 cell (204 vs 195 at the audited threshold) and at 10 deg / 5 m in retrieval top 10 (95 vs 91).
- Between 1 deg / 10 cm and 5 deg / 50 cm the counts move by 8 (dpp0.5, ret10) to 18 (dpp0.5, past4) frames: most fails are gross (wrong pose or no pose), not near-threshold.

## 30 Dec 2026 addendum: flat-definition sweep and all-rule-fail share (objection 25, rest): SCREENING

Rule fixed first: results/main/kill_lines_2026-12-30.md. Script: `python tools/eng_2026-12-30.py flatdef` (stored rows, CPU).
"Flat" = plane share of the frame >= t (audited t = 0.85). The stored ret10 / past4 rows hold only the 393 frames with t >= 0.85,
so the two real map settings can only be read at STRICTER definitions; looser ones come from the board rows of the same two
flights on the OLD map (keyframes within 20 frames, future frames included). All-rule = failed by dpp0.5, cube0.5, grid and
score ranking; share = all-rule fails / dpp0.5 fails. 2 deg / 25 cm.

| setting | flat >= | frames | dpp0.5 | cube0.5 | grid | score ranking | all-rule | share |
|---|---|---|---|---|---|---|---|---|
| retrieval top 10 | **0.85** | 393 | 92 | 101 | 123 | 143 | 70 | 76 % |
| retrieval top 10 | 0.90 | 325 | 83 | 91 | 114 | 132 | 64 | 77 % |
| retrieval top 10 | 0.95 | 272 | 79 | 83 | 104 | 118 | 61 | 77 % |
| retrieval top 10 | 0.98 | 208 | 71 | 75 | 92 | 104 | 56 | 79 % |
| 4 past keyframes | **0.85** | 393 | 169 | 173 | 187 | 195 | 136 | 80 % |
| 4 past keyframes | 0.90 | 325 | 149 | 151 | 169 | 176 | 120 | 81 % |
| 4 past keyframes | 0.95 | 272 | 130 | 129 | 146 | 155 | 108 | 83 % |
| 4 past keyframes | 0.98 | 208 | 109 | 108 | 122 | 131 | 92 | 84 % |
| old map (diagnostic) | 0.55 | 799 | 98 | 110 | 127 | 151 | 72 | 73 % |
| old map (diagnostic) | 0.70 | 576 | 96 | 102 | 120 | 139 | 70 | 73 % |
| old map (diagnostic) | 0.80 | 453 | 91 | 99 | 114 | 133 | 69 | 76 % |
| old map (diagnostic) | 0.85 | 393 | 89 | 94 | 109 | 127 | 69 | 78 % |

All-rule-fail share in the 18 threshold cells of 29 Dec:

| setting | 2 deg / 5 cm | 1 / 10 | 2 / 10 | 1 / 25 | **2 / 25** | 2 / 50 | 5 / 25 | 5 / 50 | 10 deg / 5 m |
|---|---|---|---|---|---|---|---|---|---|
| retrieval top 10 | 69 % (75 of 108) | 78 % | 76 % | 78 % | **76 %** (70 of 92) | 76 % | 76 % | 76 % | 38 % (17 of 45) |
| 4 past keyframes | 79 % (152 of 192) | 80 % | 79 % | 82 % | **80 %** (136 of 169) | 81 % | 81 % | 82 % | 54 % (54 of 100) |

KILL MET on its letter: the share leaves 60-90 % in 2 of 30 cells, both at the coarsest threshold 10 deg / 5 m (38 %, 54 %).
In the other 28 cells it is 69-84 %. The order dpp0.5 < grid < score ranking holds in all 12 flat-definition cells.
-> Printed as: "all-rule fails are 69-84 % of the best rule's fails at every flat definition and every threshold up to
5 deg / 50 cm; at 10 deg / 5 m the share drops to 38-54 %" (the rules differ mostly on gross failures: with a 5 m tolerance many
all-rule fails count as passes, the rule-specific ones stay).
Not registered, printed so nobody over-reads: dpp0.5 vs cube0.5 ties or flips at the strictest past-4 definitions (130 vs 129, 109 vs 108).
The flat fails barely grow when the definition is loosened (old map: 89 at >= 0.85, 98 at >= 0.55 of 799): the failures sit in the flattest frames.
Recount: 226 of 226 session counts agree (tools/recount_2026-12-30.py).

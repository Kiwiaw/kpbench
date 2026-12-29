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

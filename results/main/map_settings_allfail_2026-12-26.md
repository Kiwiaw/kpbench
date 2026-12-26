# T99 step 2: cube0.5 in both map settings + frames failed by every rule (26 Dec 2026)

Every number: MICRO, 2 flights (oldtown/P001 240 + hospital/P041 153 = 393 flat queries), K100, LightGlue, laptop GPU,
screening, no verdict. Kill lines: results/main/kill_lines_2026-12-26.md (commit 6e0819c3, before any number).
Recounted by a second script (results/audit/micro_recount_2026-12-26.md): all rows exact.

Map settings: ret10 = the 10 keyframes of the whole flight most similar to the query (no time information);
past4 = the 4 newest keyframes before the query; old map = keyframes within 20 frames before or after (diagnostic only).

## Flat frames that fail (of 393), all four board rules

| rule | old map | ret10 | past4 | rep5 | seconds ret10 / past4 |
|---|---|---|---|---|---|
| dpp0.5 (3D spread, incumbent) | 90 | 92 | 169 | 0.359 | 110 / - |
| cube0.5 (one pick per 0.5 m cube) | 89 | 101 | 173 | 0.305 | 116 / 39 |
| grid (image grid) | 115 | 123 | 187 | 0.303 | - |
| sd (strongest points) | 134 (row file missing) | 143 | 195 | 0.317 | - |

fail = no pose, or position error > 25 cm, or rotation error > 2 deg. rep5 = share of picks found again 5 frames later.
cube0.5 is new tonight (`tools/t99_micro_arms.py`); the other rows are the 25 Dec rows.

## Who fails the same frames (`tools/t99_allfail.py`, counts only)

| count (flat frames) | old map (3 rules, no sd row) | ret10 | past4 |
|---|---|---|---|
| failed by every rule | 67 | 70 | 136 |
| failed by at least one rule | 135 | 168 | 229 |
| failed by dpp0.5 only | 6 | 3 | 3 |
| failed by cube0.5 only | 9 | 11 | 9 |
| failed by grid only | 28 | 4 | 7 |
| failed by sd only | - | 24 | 15 |
| dpp0.5 fails, grid succeeds | 11 | 8 | 17 |
| grid fails, dpp0.5 succeeds | 36 | 39 | 35 |
| failed by every rule, hospital/P041 / oldtown/P001 | 29 / 38 | 26 / 44 | 65 / 71 |

Going from ret10 to past4, dpp0.5 gains 83 new failing frames and loses 6 (net 77 = 169 - 92). Grid also fails 68 of the 83.

## Kill lines
- KILL 1 (order flips between settings, or dpp0.5 not lowest): NOT met. Order is dpp0.5 < cube0.5 < grid < sd in both
  (92 < 101 < 123 < 143 and 169 < 173 < 187 < 195).
- KILL 2 (under 85 of the 169 past4 dpp0.5 fails failed by all four rules): NOT met, 136 of 169 (80 %); ret10: 70 of 92 (76 %).

## What it says (screening)
- The rule-invariant floor carries over to both settings: about 4 of 5 dpp0.5 failures are frames no rule solves.
- dpp0.5 over cube0.5 is 9 frames (ret10) and 4 frames (past4), on the old map 1 frame the other way (90 vs 89): inside
  MICRO noise (hidden-set / seed spread of the 25 Dec arms was up to 10 frames). Only "3D spread (dpp0.5 or cube0.5) below
  grid below sd" is stable across the three maps.
- past4 is 2.9 times cheaper per arm than ret10 on the laptop (39 s vs 116 s), so a both-settings run costs about
  1.3x a ret10-only run, not 2x. The GPU-h re-cost of the held items was not done tonight.

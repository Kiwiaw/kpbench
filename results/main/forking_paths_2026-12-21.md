# MAIN: forking-paths checks on the board headline (file opened by the engineer 2026-12-22, dispatch 13:45 MAIN; the analyst appends)

## Check 1: leave-4-flights-out re-score of grid - dpp0.5 (written before any number)
- Headline: grid - dpp0.5 flat fail +3.03 pt [+1.43, +4.78], 247 vs 192 of 1813 (true flight blocks, T93).
- Left out: the 4 flights that hold 33 of the 42 oracle-rescuable frames (hospital P041, oldtown P001, oldtown P007, hospital P043).
- Read: paired difference on the remaining 27 flights with the same block bootstrap (kpbench.stats.paired_diff, 20-frame blocks keyed by flight name,
  1000 draws, seed 0), plus the flight sign test on all 31 and on the 27. The 31-flight interval is recomputed first and must give +3.03 [+1.43, +4.78].
- RULE: the 27-flight interval crosses 0 -> the headline is quoted as "driven by 4 of 31 flights", not as a board-wide effect.

### Result (engineer 2026-12-22)
**The interval does not cross 0 without the 4 flights: +1.80 pt [+0.33, +3.65]. The headline stays a board-wide effect, at about 60 % of its size.**

| flat frames | flights with flat frames | grid fails | dpp0.5 fails | grid - dpp0.5, pt [95 %] 1000 draws | 10000 draws | flights dpp0.5 better / worse / tied | sign test p |
|---|---|---|---|---|---|---|---|
| all 1813 | 27 | 247 | 192 | +3.03 [+1.40, +4.74] | [+1.43, +4.78] | 11 / 3 / 13 | 0.029 |
| 1112 (4 flights left out) | 23 | 72 | 52 | +1.80 [+0.33, +3.65] | [+0.29, +3.90] | 7 / 3 / 13 | 0.172 |

- The 31-flight row reproduces the published interval (10000 draws [+1.43, +4.78]; 1000 draws [+1.40, +4.74] as in T93).
- The 4 left-out flights hold 701 of the 1813 flat frames (39 %) and 140 of dpp0.5's 192 flat fails (73 %), so removing them cuts power as well as effect:
  relative gap 247/192 = 1.29x on all, 72/52 = 1.38x on the rest.
- Sign test alone no longer passes on the rest (7 / 3, p 0.17; 13 flights tied at equal fail %). Only 27 of the 31 flights have any flat frame: say "27 flights" in the text.
- Script: tools/maxinl_switcher.py (block bootstrap = kpbench.stats.paired_diff, 20-frame blocks keyed by flight name).

# MAIN: forking-paths checks on the board headline (file opened by the engineer 2026-12-22, dispatch 13:45 MAIN; the analyst appends)

## Check 1: leave-4-flights-out re-score of grid - dpp0.5 (written before any number)
- Headline: grid - dpp0.5 flat fail +3.03 pt [+1.43, +4.78], 247 vs 192 of 1813 (true flight blocks, T93).
- Left out: the 4 flights that hold 33 of the 42 oracle-rescuable frames (hospital P041, oldtown P001, oldtown P007, hospital P043).
- Read: paired difference on the remaining 27 flights with the same block bootstrap (kpbench.stats.paired_diff, 20-frame blocks keyed by flight name,
  1000 draws, seed 0), plus the flight sign test on all 31 and on the 27. The 31-flight interval is recomputed first and must give +3.03 [+1.43, +4.78].
- RULE: the 27-flight interval crosses 0 -> the headline is quoted as "driven by 4 of 31 flights", not as a board-wide effect.

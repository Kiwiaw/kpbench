# T75 objection 26: pool or rule, MICRO, 29 Dec 2026: SCREENING

Rule fixed first: results/main/kill_lines_2026-12-29.md. Script: `python tools/eng_2026-12-29.py pool ret10|past4`.
MICRO = 393 flat queries, 2 flights, RaCo, K100, LightGlue, laptop GPU. Two flights = screening, no verdict.

Pool P = the P strongest candidates with depth; the rule only sees those. Toy: 1500 candidates with depth, P = 300 -> the rule picks its 100 from the 300 strongest.
Code fact (read before any run): the stored grid rows already use a pool of 400 (pickers.pool_of), so "grid on the full pool" never existed.
Reproduction: grid at P 400 = 123 / 187 (exact).

Flat fails of 393, retrieval top 10 / 4 past keyframes:

| rule | P 300 | P 400 | P 500 | P 2000 (dpp0.5: all with depth) |
|---|---|---|---|---|
| grid | 133 / 189 | 123 / 187 (stored) | 124 / 181 | 123 / 185 |
| ssc (stored rows) | 149 / 211 | | 144 / 207 | 127 / 204 |
| dpp0.5 | 102 / 174 | | 96 / 166 | 92 / 169 (stored) |
| score ranking (no pool) | 143 / 195 | | | |

grid vs ssc at the same pool, retrieval top 10 (only grid fails / only ssc fails): P 300 12 / 28, P 500 11 / 31, P 2000 18 / 22.
4 past keyframes: 18 / 40, 10 / 36, 20 / 39. rep5 of grid: 0.312 / 0.303 / 0.295 / 0.250 at P 300 / 400 / 500 / 2000; dpp0.5 0.363 / 0.362 (all: 0.359).

VERDICT BY THE REGISTERED LINE: grid at pool 300 = 133, inside 128-142 -> "not separable on MICRO", no claim. 'Quota vs suppression' is
neither dropped for good nor confirmed.

What the table shows (screening, not a claim):
- Pool depth matters below about 400 for every rule: 300 instead of the largest pool costs grid +10, dpp0.5 +10, ssc +22 frames (ret10).
- Above 400 grid is flat (123 / 124 / 123): the stored grid number does not depend on its pool cut.
- At the SAME pool grid stays ahead of ssc by 16 (P 300) and 20 (P 500) frames in ret10, 22 and 26 in past4; at P 2000 the gap is 4 in ret10
  (inside the roughly 10-frame MICRO noise) and 19 in past4. So ssc's rise when capped is mostly its own pool sensitivity, and the rule
  difference grid vs ssc is visible at small pools, not at the full pool in ret10.
- dpp0.5 at pool 300 (102 / 174) is still below grid at any pool (123 / 181 at best): the dpp0.5 lead is not a pool effect.
- Caveat: the pooled dpp0.5 arms go through a wrapper whose fill step was not reproduced at the full pool (no such arm run).

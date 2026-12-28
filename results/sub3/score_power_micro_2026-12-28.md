# T100 step 3: score-power quality for dpp0.5 (28 Dec 2026). KILL MET: quality-scale axis closed

MICRO = 393 flat queries (oldtown/P001 + hospital/P041), K100, RaCo, LightGlue, laptop GPU, both map settings. Screening.
Pre-registration first: results/sub3/score_power_prereg_2026-12-28.md (commit 553233ad). Numbers:
results/sub3/score_power_micro_2026-12-28.json; code kpbench/scorepow.py (`dppsp0.5g<g>`, `dppsp0.5c`), tools/t100_scores.py,
tools/t100_step3.py.

## (a) True scores stored
True RaCo ranker scores for all 1472 frames of the two flights (883 + 589) in a side file next to the cache
(`<slug>_raco_scores.npz`); 1472 of 1472 frames match the cached candidates in the cached order with non-increasing scores.
The candidate cache was not written.

## (b) Evaluability: yes
| count on the 393 query frames | value | rule |
|---|---|---|
| candidates with depth and score > 0 per frame, median (10 % / min) | 1962 (1331 / 555) | >= 200 |
| frames whose best score is <= 0 | 0 | <= 4 |
| raw dpp0.5 picks with score <= 0 | 0.04 % of picks, in 3 frames | info |

## (c) Arms (flat fails of 393)
| arm | ret10 | past4 | rep5 | mean pick rank | qualities at the floor (s > 0) |
|---|---|---|---|---|---|
| raw dpp0.5 (rank form, stored) | 92 | 169 | 0.359 | 139 | 0 |
| C: rank form, positive pool only | 93 | 167 | 0.359 | 139 | 0 |
| g = 0.918 | 92 | 166 | 0.288 | 353 | 1 |
| g = 1.836 | 91 | 158 | 0.318 | 273 | 510 |
| bar | <= 102 | <= 179 | >= 0.369 | | 0 |

- KILL MET: no arm reaches rep5 >= 0.369 (0.288 and 0.318, both BELOW raw 0.359). The score-value quality picks much deeper
  in the ranking (mean rank 273-353 vs 139) and loses repeatability. The quality-scale axis is closed for good; the SUB3 claim
  stays N14 +0.0108 and the K400 line.
- Both arms are also void on the floor rule (510 and 1 qualities at the floor among positive candidates).
- Control C is within 2 frames of raw in both settings: cutting the pool to positive scores is not a treatment here.
- Fails do not move in ret10 (91 / 92 vs 92). In past4 the void g = 1.836 arm has 158 vs 169 (11 frames, just past the
  10-frame read line, on a void arm, 2 flights): noted, not a result.
- Objection 22 ("the rank-form quality is arbitrary"): replacing it by the true score value changes flat fails by 0-1 frames in
  ret10 and costs 0.04-0.07 rep5, so the rank form is not what produces the result.

## Caveats (independent diff review, 28 Dec: no count-changing bug)
- Score alignment with the cached candidates is checked on the first 300 candidates per frame (plus equal count and
  non-increasing scores); the arms pick at mean rank 273-353, so alignment deeper in the list is assumed, not verified.
- The floor and rank-form counters cover the 393 query frames, not the map keyframes: lower bounds (both arms are void already).
- Control C equals dpp0.5 exactly when every score is positive (tested).

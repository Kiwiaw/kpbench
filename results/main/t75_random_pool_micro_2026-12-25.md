# T75: score-blind random within the 200 strongest, both map settings (MICRO, run 2026-12-25, screening)

**Verdict: kill NOT met; the second clause applies.** Random-of-200 is far worse than grid and also worse than score ranking, in both settings. Ignoring the score order inside the strong set does not explain grid's gain.

- Rule, written first: `t75_random_pool_rule_2026-12-25.md`. Script `tools/t75_random_pool.py`, raw `t75_random_pool_micro_2026-12-25.json`, rows `results/eval/micro/raco_rnd200s<k>_K100_lg_<mode>.json.gz`.
- MICRO: 393 flat queries, 2 flights, both among the 4 heaviest board flights, K100, LightGlue, clean worktree branch `past4-map`, code diff reviewed independently (pool = the 200 strongest confirmed on all 1472 cached frames).
- `rnd200s<k>`: 100 of the 200 strongest, uniformly at random, seeds 0 / 1 / 2 (mean pick rank 99.7 / 99.7 / 99.2). Fail = no pose, > 25 cm or > 2 deg.

Flat fails of 393:

| picker | `ret10` (main) | `past4` (second) | old `same` map (reference) | rep5 |
|---|---|---|---|---|
| grid | 123 | 187 | 115 | 0.303 |
| sd (score ranking) | 143 | 195 | 134 | 0.317 |
| random of top 200, seeds 0 / 1 / 2 | 191 / 184 / 192 | 243 / 239 / 248 | not run | 0.271 |
| random, mean | **189.0** | **243.3** | | |

| check | `ret10` | `past4` |
|---|---|---|
| random - grid | +66.0 frames | +56.3 frames |
| random - sd | +46.0 frames | +48.3 frames |
| KILL: random <= grid | NOT met | NOT met |
| clause "random >= sd: score-blindness alone explains nothing" | applies | applies |

Reading (screening, 2 flights):
- A score-blind draw from the same strong pool loses 46-48 frames to plain score ranking, so dropping the score order by itself hurts. Grid, which also ignores most of the order, gains 20 (ret10) and 8 (past4, under the 10-frame spread, not read) over score ranking. What separates grid from random is where the points sit, at a similar pick rank (grid 85.2, random 99.5).
- So "grid's gain is only score-blindness" is ruled out on MICRO. It does not show that spread helps in the past-4 setting: grid - sd is 8 frames there.
- Limits: the random arm has no depth filter and no repeat-check, as registered; grid and sd follow their own rules. rep5 drops to 0.271, so part of the loss may be weaker points, not layout: the pool-matched comparison controls the pool, not the within-pool strength (mean rank 99.5 vs 85.2).

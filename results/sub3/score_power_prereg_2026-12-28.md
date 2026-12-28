# T100 step 3: score-power quality for dpp0.5, pre-registration (28 Dec 2026, before any arm)

- Quality: q = (s / max s)^g for a candidate with ranker score s > 0 (max over the frame's candidates with depth).
  Toy: s = 800, max s = 1600, g = 1.836 -> q = 0.5^1.836 = 0.28.
- A candidate with s <= 0 gets q = 1e-6: never chosen by the DPP; it is used only as fill, in score order, when fewer than K
  positive candidates with depth exist.
- A frame with max s <= 0 uses the rank form and is counted; more than 4 such frames (1 % of 393) -> void.
- Arms: g = 1.836 and g / 2 = 0.918, plus control C = rank-form dpp0.5 on the same positive-only pool.
- Evaluability: median number of candidates with depth and s > 0 per frame >= 200, else no arm is run.
- Read: against raw dpp0.5 (flat fails 92 ret10 / 169 past4, rep5 0.359) and against C. C off raw by more than 10 frames in a
  setting = the pool cut is reported as its own treatment.
- Setup: MICRO 393 flat, K100, LightGlue, ret10 and past4, picks saved. True RaCo ranker scores for all query and map frames
  go to a side file; the candidate cache is not touched.
- Reported: flat fails, rep5, mean pick rank, number of qualities at the floor among s > 0 candidates (must be 0).
- KILL: neither arm reaches rep5 >= 0.369 at flat fails <= 102 (ret10) AND <= 179 (past4) -> quality-scale axis closed for
  good; the SUB3 claim stays N14 +0.0108 and the K400 line. Positive pool under 200 -> closed as not evaluable without a free
  parameter. Any quality at the floor among s > 0 candidates -> arm void.
- A pass is only a flag for a DEV tune, never a verdict (2 flights).

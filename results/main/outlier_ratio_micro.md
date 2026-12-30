# T97 follow-up: outlier-ratio probe on the all-rule fails, MICRO, 30 Dec 2026: SCREENING

Rule fixed first: results/main/kill_lines_2026-12-30.md. Script: `python tools/eng_2026-12-30.py probe ret10|past4`.
MICRO = 393 flat queries, 2 flights, RaCo, LightGlue, laptop GPU. Two flights = screening, no verdict.

Frames = the flat frames failed by all four rules (grid, score ranking, dpp0.5, cube0.5) at K100, matched again with every cached
candidate (no selection), keeping the LightGlue confidence of every match. Freeze checks reproduce: 4 of 70 / 6 of 136 pass,
28 / 31 frames hold >= 12 true matches. "True match" = map point lands within 3 px of the matched pixel under the TRUE pose.

## (a) Oracle filter: the solver gets only the true matches (upper bound, uses the true pose, not a method)

| setting | frames with >= 12 true matches | pass with all matches | pass with only the true matches | median true matches |
|---|---|---|---|---|
| retrieval top 10 | 28 of 70 | 4 | **25** | 80 |
| 4 past keyframes | 31 of 136 | 6 | **28** | 50 |

KILL NOT MET (25 of 28 >= 14). On these frames the correct matches are enough for a pose within 2 deg / 25 cm; the solver loses
them among the wrong ones. So the floor has two parts: 42 of 70 (ret10) / 105 of 136 (past4) frames have fewer than 12 true
matches even with all 2000 candidates (matching limit), 28 / 31 have enough but are drowned (outlier-ratio limit).
Toy: 1700 matches, 80 true -> 4.7 % true; with a 3-point sample almost every draw contains a wrong match.

## (b) Realisable filter: keep the N most confident matches (LightGlue confidence), all 70 / 136 frames

Pass counts; cell value = median over solver seeds 1-3 (seed 0 next to it).

| setting | N | seed 0 | seeds 1 / 2 / 3 | cell | frames keeping >= 12 true matches | median true matches kept |
|---|---|---|---|---|---|---|
| retrieval top 10 | 50 | 2 | 2 / 2 / 2 | 2 | 4 | 0 |
| retrieval top 10 | 100 | 2 | 3 / 3 / 2 | **3** | 10 | 0 |
| retrieval top 10 | 200 | 2 | 2 / 1 / 2 | 2 | 17 | 0 |
| 4 past keyframes | 50 | 8 | 7 / 5 / 8 | **7** | 11 | 0 |
| 4 past keyframes | 100 | 6 | 6 / 7 / 5 | 6 | 17 | 0 |
| 4 past keyframes | 200 | 6 | 6 / 5 / 6 | 6 | 19 | 0 |

KILL MET: the best cell rescues 3 of 70 in retrieval top 10 (< 10; unfiltered 4 of 70, re-seed noise 5 of 70). The match
confidence does not rank the true matches first: among the 100 most confident only 10 of the 28 frames still keep >= 12 true
matches. Diagnosis only, no MAIN candidate from confidence filtering. past4: 7 of 136 at best (unfiltered 6).

## (c) The count at other cut-offs (all candidates)

| setting | >= 6 true | >= 12 true | >= 20 true |
|---|---|---|---|
| retrieval top 10 (70) | 32 | 28 | 27 |
| 4 past keyframes (136) | 41 | 31 | 29 |

The split barely moves with the cut-off: frames either hold dozens of true matches or almost none.

## Reading (screening, 2 flights)
- Wording for the floor: "at unlimited budget about 40 % (ret10) / 23 % (past4) of the all-rule fails hold enough correct matches
  for a pose; they fail because the correct matches are a few percent of the returned ones; the rest have no usable matches".
- What would rescue the 28 / 31 is a better outlier filter than LightGlue confidence (not tested here: geometric pre-filters,
  planar hypothesis, sequential RANSAC). The oracle row is the ceiling for any of them: 25 / 28.
- Checks: 226 of 226 counts of the session recounted by tools/recount_2026-12-30.py from the per-frame files
  (results/eval/micro/outlier_probe_<map>.json.gz). The solver passes themselves are one run of one script.

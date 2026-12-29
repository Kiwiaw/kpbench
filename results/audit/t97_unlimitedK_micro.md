# T97 objection 27: the all-rule fails at unlimited K, MICRO, 29 Dec 2026: SCREENING

Rule fixed first: results/main/kill_lines_2026-12-29.md. Script: `python tools/eng_2026-12-29.py unlimk ret10|past4`.
MICRO = 393 flat queries, 2 flights, RaCo, LightGlue, laptop GPU, seed 0. Two flights = screening, no verdict.

Frames = the flat frames failed by all four rules (grid, score ranking, dpp0.5, cube0.5) at K100. Groups reproduce (70 = 42 / 2 / 26, 136 = 39 / 24 / 73).
Unlimited K = no selection: every cached candidate (2000 per frame) on the query and on every map keyframe.
Deviation from the kill-line text: coded as "all candidates in score order", not picker `sd` at K 2000, because `sd` drops the
candidates without depth (1969 of 2000 on the first frame) and the scorer demands exactly K picks. Decided before any number existed.
"True match" = match whose map point lands within 3 px of the matched pixel under the TRUE pose. Toy: 1700 matches, 24 within 3 px -> 24.

| setting | group | frames | pass 2 deg / 25 cm at unlimited K | >= 12 true matches at unlimited K (K100) | median matches returned | median true matches |
|---|---|---|---|---|---|---|
| retrieval top 10 | pose under every rule | 42 | 3 | 22 (5) | 1685.5 | 23.5 |
| retrieval top 10 | no pose under every rule | 2 | 0 | 0 (0) | 213 | 0 |
| retrieval top 10 | mixed | 26 | 1 | 6 (0) | 357.5 | 1.5 |
| retrieval top 10 | all | 70 | **4** | 28 (5) | | |
| 4 past keyframes | pose under every rule | 39 | 0 | 14 (1) | 1327 | 0 |
| 4 past keyframes | no pose under every rule | 24 | 2 | 3 (0) | 64.5 | 0 |
| 4 past keyframes | mixed | 73 | 4 | 14 (0) | 270 | 0 |
| 4 past keyframes | all | 136 | **6** | 31 (1) | | |

KILL NOT MET: 4 of 70 pass at unlimited K (kill: more than 12). The floor stands and is printed with this count:
"66 of 70 (retrieval top 10) and 130 of 136 (4 past keyframes) still fail when no keypoint is discarded".

What must be said next to it (new today):
- The budget does hide correct matches: frames with >= 12 true matches rise from 5 to 28 of 70 (1 to 31 of 136). So "these frames
  have no correct matches at any budget" is FALSE for 28 / 31 of them.
- They still fail because the true matches are a tiny share of what the matcher returns (median 23.5 true of about 1690 in the
  pose-under-every-rule group, about 1.4 %): the pose solver cannot find them. This is an outlier-ratio limit, not a missing-match limit.
- So the correct wording is "outside the reach of K100 selection AND of no selection with this matcher and solver", not "unmatchable".
  A selection rule that kept the true matches and dropped the rest would have material on 28 of 70 frames; no rule tested here does that.
- 14 of 42 and 20 of 39 pose-under-every-rule frames have zero true matches even with all 2000 candidates: those are a hard floor.
Recount: tools/t97_session_recount_2026-12-29.py, 57 of 57 counts of the session exact (json + gzip only).

# T75: score-blind random within the top 200 (kill line written 2026-12-25 before any number; dispatch 18:25 SUB4)

Why: at pool 200, SSC equals score ranking (134 = 134 flat fails of 393) while grid gets 115 at about the same mean pick rank (85.2 vs 83.4).
Unknown: do grid's 19 frames come from spatial spread, or from merely ignoring the score order inside the strong set?
Control `rnd200s<k>`: 100 candidates drawn uniformly at random from the 200 strongest of the frame (no depth filter, no spread, no score
order), seeds k = 0, 1, 2; the draw is fixed per (flight, frame, seed). Toy: top 200 = ranks 0..199 -> e.g. ranks 3, 7, 8, 15, ... (mean rank ~100).
MICRO: 393 flat queries, 2 flights, both among the 4 heaviest board flights, K100, LightGlue: screening.
Run in `ret10` AND `past4`, next to grid and sd re-run in the same two settings (reference in the old `same` map: grid 115, sd 134).
The picker lives in `tools/t75_random_pool.py` (no edit to pickers.py).

KILL: mean of the 3 seeds <= grid in the same setting -> grid's MICRO gain is not attributed to spatial spread; ed. 59 / 60 may not write
"spread helps" for the depth-free tier. Random >= sd -> score-blindness alone explains nothing. Differences under 10 frames are not read.

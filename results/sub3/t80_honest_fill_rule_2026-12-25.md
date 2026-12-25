# T80: honest fill arms, both map settings (kill lines written 2026-12-25 before any number; dispatch 18:25 SUB3)

Post hoc screening on MICRO: 393 flat queries, 2 flights, K100, LightGlue, r 0.05 noise on the picker's depth as on 23-24 Dec.
Why: the fill arm of 24 Dec (95 / 95 / 95 vs pixel DPP 109, old `same` map) only changed what the PICKER saw; about 30 of 100 picks sat on
filled candidates whose TRUE depth still made the map point. That is an upper bound, not a sparse-depth result.

Same 3 hidden sets as before (30 % of the candidates with depth, seeds 1 / 2 / 3; a hidden candidate reads the depth of the nearest kept
candidate in the image; all candidates stay eligible). Picker `fl0.3s<k>+nz0.05s<k>+dpp0.5`. New: what a pick on a filled candidate does in the MAP.
- **hf (lower bound):** its map point is built from the FILLED depth (wrong 3D point when the neighbour's depth is wrong).
- **hd (drop):** it builds no map point (the keyframe keeps fewer than K points).
Kept candidates use true depth in the map, as in every earlier arm. Query side unchanged (PnP needs no query depth).
Toy: keyframe pick at pixel 20, true depth 5 m, hidden; nearest kept candidate (pixel 10) has 2 m. Old fill arm: map point at 5 m.
hf: map point at 2 m. hd: no map point.

Run in `ret10` AND `past4` (map_settings_2026-12-25.md), from the clean worktree branch. Comparators re-run in the same two settings:
grid, pixel DPP (`dpp2d120a1`), full-depth `dpp0.5`. The old 115 / 109 / 90 are the `same` map and are not the comparators.
Reported per setting: flat fails of 393 per hidden set and mean, rep5, picks on filled candidates per frame.

KILL: hf AND hd both >= pixel DPP of the same setting, on the mean of the 3 hidden sets -> fill is a selection-side artefact; tier 2
stays "upper bound with depth at nearly every candidate"; no further fill variant on MICRO.
Differences under 10 frames (the seed spread 110-120) are not read. An arm below pixel DPP changes wording only: a pre-registered board
arm in T80 item B is owed before any claim.
Run only if the map-mode smoke (T99) passed and the fill arm was not void (results/audit/t80_recount_2026-12-25.md: not void).

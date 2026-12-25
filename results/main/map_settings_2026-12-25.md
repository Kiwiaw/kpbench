# Map settings: what exists, and the past-4 definition (written 2026-12-25 before the code; dispatch 18:25 MAIN, T99)

Rule (Kinga, 15 Dec 2026): every run from now on reports two map settings, side by side.
- **Main, `ret10`:** database = all keyframes of the flight; the query is matched against the 10 keyframes retrieved by image similarity. No time information. Exists in `kpbench/bench.py` (`ret<k>`), not in `kpbench/evaluate.py`.
- **Second, `past4`:** the 4 most recent PAST keyframes of the query, no future frame. Does not exist in kpbench yet.
- **Old, `same`:** keyframes within 20 frames before OR after the query (usually 4, two of them in the future). Diagnostic only.

## What uses which setting

| numbers | setting |
|---|---|
| board rows (`results/runs/raco_*_K100_same_lg`, 31 flights; leaderboard 192 / 227 / 247 / 295 of 1813) | `same` |
| every gate and tune so far | `same` |
| every MICRO arm of 23-24 Dec (T80 noise / eligibility / fill / block holes, T75 SSC, cand14 seed retest) | `same` (`kpbench.evaluate` has no other mode) |
| `ret10` rows of grid, sd, dpp0.5 | none on the laptop |
| `past4` rows of grid, sd, dpp0.5 | none anywhere (mode missing) |

Validity check today, clean worktree at commit 7eb117fa (none of the uncommitted edits of the main folder): grid / sd / dpp0.5 on MICRO, K100, LightGlue, `same` = 115 / 134 / 90 flat fails of 393. Reproduced exactly.

## Definition of `past<k>` (fixed before the code)

Keyframes are every 10th frame of the flight (0, 10, 20, ...); a query q is never a keyframe.
`past4` map of query q = the 4 keyframes with the largest index below q: floor(q / 10) * 10, and the three before it.
- Toy: q = 57 -> keyframes 50, 40, 30, 20. The old `same` map of q = 57 is 40, 50, 60, 70 (60 and 70 are future frames).
- Near the start of a flight fewer than 4 past keyframes exist: q = 17 -> 10, 0; q = 3 -> 0. The query is kept, with the keyframes that exist (never a future one).
- Age of the map: the newest keyframe is 1-9 frames old, the oldest 31-39; in `same` the farthest keyframe is at most 20 frames away. So `past4` is harder by construction, not only "no future".
- Everything else unchanged: each keyframe contributes the same picker's K points with true depth and true pose, LightGlue per keyframe, same solver, same fail rule.
- Code: new module `kpbench/mapmodes.py` (one function: map mode -> keyframes of a query), `--map` in `kpbench.evaluate` (default `same`, rows unchanged), and the hook in `bench.py` as one separate small commit. Run ids and saved file names carry the mode.

## Smoke and kill lines (written before any number)

Smoke: grid, sd, dpp0.5, K100, LightGlue, MICRO (393 flat queries, 2 flights, both among the 4 heaviest board flights), in `ret10` and `past4`. Every number labelled "smoke, 2 flights, diff unreviewed, no verdict".
Checks of the code: `--map same` reproduces 115 / 134 / 90; in `past4` no keyframe index >= q on any query; in `ret10` exactly 10 keyframes per query.

KILL:
- `same` through the new code is off by >= 1 frame -> the mode is not used today, every held item is marked "NOT RELEASABLE, both-map rule".
- mode not built and smoke-tested within the hour -> same marking, SUB3 / SUB4 take their no-compute fallback, build continues 26 Dec.
- in `ret10` or `past4`, dpp0.5 is not the lowest of the three on MICRO, or grid is not below sd -> "board ordering is map-setting dependent", flagged to SUB4 before any release.

## Smoke result (run 2026-12-25, after the text above; smoke, 2 flights, diff unreviewed at run time, no verdict)

MICRO = 393 flat queries (oldtown/P001 240, hospital/P041 153; both among the 4 heaviest board flights), K100, LightGlue, clean worktree branch `past4-map`.
Script `tools/past4_smoke.py`, raw `results/main/past4_smoke_2026-12-25.json`, rows `results/eval/micro/raco_<picker>_K100_lg_<mode>.json.gz`.

Flat fails of 393 (fail = no pose, > 25 cm or > 2 deg):

| picker | `same` (old, reference) | `ret10` (main) | `past4` (second) | rep5 (same in all three) |
|---|---|---|---|---|
| grid | 115 | 123 | 187 | 0.303 |
| sd (score ranking) | 134 | 143 | 195 | 0.317 |
| dpp0.5 | 90 | 92 | 169 | 0.359 |

Code checks:

| check | result |
|---|---|
| `--map same` through the new code = 115 / 134 / 90 | PASS, exact |
| `past4`: queries with a keyframe at or after the query | 0 of 393 |
| `past4`: newest keyframe = floor(q / 10) * 10 | 393 of 393 |
| `past4`: queries with fewer than 4 keyframes (start of flight) | 16 of 393 (9 + 7) |
| `ret10`: queries without exactly 10 distinct keyframes | 0 of 393 |
| `ret10`: share of the old `same` keyframes that are also retrieved | 0.84 / 0.81 |
| `ret10`: queries whose retrieved set holds a future keyframe | 386 of 393 (retrieval uses no time, by design) |
| `kpbench.run --map past4` (bench.py hook) vs `kpbench.evaluate --map past4`, grid, hospital/P041 | 153 of 153 rows identical |

Kill lines: none met. `same` reproduced; mode built and smoke-tested; in both new settings dpp0.5 is the lowest and grid is below sd.

Reading (screening only):
- `ret10` costs little here: +8 / +9 / +2 frames. `past4` is a different regime: 43-50 % of these flat queries fail (169-195 of 393), about 1.5-1.9x the old map. The map is up to 39 frames old and has no frame ahead of the camera.
- The order holds, but the gaps change: dpp0.5 - grid is 25 / 31 / 18 frames (same / ret10 / past4), grid - sd is 19 / 20 / 8. The 8 frames in `past4` are under the 10-frame seed spread, so "grid beats score ranking" is not shown in the second setting on MICRO.
- Time per run on the laptop: `ret10` about 2x `same` (250-279 s vs 114-136 s; every keyframe of the flight is picked and retrieved), `past4` = `same`. The re-cost of the held items is not done here.
- Not done: no board rows in either setting (Euler), no interval, one seed.

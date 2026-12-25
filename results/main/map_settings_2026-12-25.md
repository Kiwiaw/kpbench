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

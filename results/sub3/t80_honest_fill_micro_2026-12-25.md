# T80: honest fill arms in both map settings (MICRO, run 2026-12-25, post hoc screening)

**Verdict: kill NOT met.** With the map point built from the filled depth (hf), the fill arm stays below pixel DPP in both settings (26 and 13 frames). Dropping those map points (hd) is level with or worse than pixel DPP in the past-4 setting.

- Rule and kill lines, written first: `t80_honest_fill_rule_2026-12-25.md`. Script `tools/t80_honest_fill.py`, raw `t80_honest_fill_micro_2026-12-25.json`, rows `results/eval/micro/raco_{hf,hd}0.3s<k>+..._K100_lg_<mode>.json.gz`.
- MICRO: 393 flat queries, 2 flights (both among the 4 heaviest), K100, LightGlue, clean worktree branch `past4-map`; code diff reviewed independently (OK as screening).
- Arms: 30 % of the candidates with depth are hidden (same 3 hidden sets as 23-24 Dec); a hidden candidate reads the depth of its nearest kept neighbour; the picker (dpp0.5, r 0.05 noise) sees that. About 30 of 100 picks sit on filled candidates (30.0 / 30.6 / 30.7).
  - **hf:** such a pick builds its map point from the filled depth. **hd:** it builds no map point.
- Fail = no pose, > 25 cm or > 2 deg. Comparators re-run in the same setting. Differences under 10 frames are not read.

Flat fails of 393:

| arm | `ret10` (main): sets 1 / 2 / 3 | mean | `past4` (second): sets 1 / 2 / 3 | mean | rep5 |
|---|---|---|---|---|---|
| dpp0.5, full depth | 92 | 92 | 169 | 169 | 0.359 |
| **hf** (filled-depth map point) | 100 / 98 / 100 | **99.3** | 164 / 165 / 163 | **164.0** | 0.364 |
| **hd** (no map point) | 113 / 109 / 118 | **113.3** | 190 / 187 / 184 | **187.0** | 0.364 |
| grid | 123 | 123 | 187 | 187 | 0.303 |
| pixel DPP (dpp2d120a1) | 125 | 125 | 177 | 177 | 0.293 |

Against pixel DPP of the same setting (negative = fewer fails):

| arm | `ret10` | `past4` |
|---|---|---|
| hf | -25.7 (read) | -13.0 (read) |
| hd | -11.7 (read, just past 10) | +10.0 (not better) |

Kill check ("hf AND hd both >= pixel DPP on the mean"): ret10 99.3 and 113.3 vs 125 -> NOT met; past4 164.0 vs 177 -> NOT met (hd 187.0 alone is >= 177).

Reading (screening, 2 flights, one noise level, no interval):
- The 24 Dec fill result was not only a true-depth leak: with the wrong (filled) depth in the map the arm costs about 7 frames against full depth in ret10 (99.3 vs 92) and is level with it in past4 (164.0 vs 169, 5 frames, not read).
- Why filling beats dropping: on these flat frames the nearest neighbour's depth is nearly right, so a filled map point is still usable; dropping removes about 30 of 100 map points per keyframe and costs 14 frames (ret10) and 23 frames (past4) against hf.
- Limit: MICRO is flat frames only, which is the best case for nearest-neighbour fill. Kept candidates still carry noise-free depth in the map. hf below full depth in past4 is inside the spread and means nothing.
- By the rule this changes wording only ("selection and map both tolerate nearest-neighbour fill at 30 % holes on flat frames, MICRO"); a pre-registered board arm in T80 item B is owed before any claim.

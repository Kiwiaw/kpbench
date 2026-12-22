# MAIN: realisable max-inlier switcher on the board frames (engineer 2026-12-22, dispatch 13:45 MAIN)
Diagnostic on looked-at frames (the same 1813 flat board frames as the oracle floor of 21 Dec). Not a gate, not a selector.

## Written before any number
- Rule: per frame run the member pickers and keep the pose with the most PnP inliers (`n_inl` in the stored rows). No ground truth in the choice.
  Ties go to the first member in the order dpp0.5, cube0.5, grid, sd. A missing row or no pose counts as -1 inliers.
- Arms: pair = dpp0.5 + cube0.5; four = dpp0.5 + cube0.5 + grid + sd.
- Rows: J2 row mirror (31 flights, K100, LightGlue, same map), flat = plane_frac >= 0.85, fail = no pose, > 25 cm or > 2 deg.
- Read: flat fails of 1813 (bar 172 = 20 fewer than dpp0.5's 192), all-frames fails of 18571 (guard <= 294), flights better / worse / tied
  vs dpp0.5 on flat fail %, and the flat count without the two MICRO flights (oldtown P001, hospital P041).
- KILL: pair > 172 AND four > 172 -> the per-frame switcher line is closed, no T8 tune family on it.
  Also closed if an arm is <= 172 only with the MICRO flights included and the other 29 flights give < 5 fewer flat fails than dpp0.5.
- If the rows carry no n_inl for any of the 4 pickers: say so, no number.

## Result
**KILL MET: pair 188 and four 220 flat fails of 1813, both above the bar 172. The per-frame max-inlier switcher line is closed; no T8 tune family on it.**

| arm (31 flights, K100, LightGlue) | flat fails of 1813 | vs dpp0.5, flat pt [95 %] | all fails of 18571 | flat fails, 29 non-MICRO flights | flights better / worse / tied |
|---|---|---|---|---|---|
| dpp0.5 (incumbent) | 192 | - | 257 | 103 | - |
| pair: dpp0.5 + cube0.5, more inliers | 188 | -0.22 [-0.61, +0.11] | 254 | 105 | 3 / 2 / 22 |
| four: + grid + sd, most inliers | 220 | +1.54 [+0.33, +2.93] | 282 | 129 | 4 / 6 / 17 |
| oracle (21 Dec, uses the fail label) | pair 164, four 150 | | | | |

- All 4 pickers carry n_inl on every posed row (0 missing). Flights with at least one flat frame: 27 of 31.
- Pair: the rule switches away from dpp0.5 on 184 flat frames: 7 rescued, 3 broken, 23 fail both ways, 151 fine both ways. It keeps 4 of the oracle's 28 rescues;
  outside the two MICRO flights it is 2 frames WORSE than dpp0.5 (105 vs 103).
- Four: switches on 1063 flat frames: 18 rescued, 46 broken. More inliers does not mean a better pose on flat frames: grid and sd often return
  more inliers on the dominant plane and a wrong pose. All-frames guard is fine (282 <= 294) but irrelevant.
- Reading: inlier count is not a usable frame-level cue for which rule to trust; the 42 oracle-rescuable frames need a cue that sees the failure
  (pose consistency, spread of inliers), not the count. Post hoc on board frames; script tools/maxinl_switcher.py, numbers maxinl_switcher_2026-12-22.json.

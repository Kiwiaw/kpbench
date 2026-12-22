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

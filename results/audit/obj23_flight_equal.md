# Objection 23: flight-equal weights for grid minus dpp0.5 on the board, 30 Dec 2026

Rule fixed first: results/main/kill_lines_2026-12-30.md. Script: `python tools/eng_2026-12-30.py obj23` (stored board rows, CPU).
Board rows: 31 flights, K100, LightGlue, OLD map (keyframes within 20 frames, future frames included), flat = plane share >= 0.85,
2 deg / 25 cm. Counts reproduce exactly: dpp0.5 192, grid 247 of 1813 flat frames.

Flight-equal = each flight's flat fail % counts once, whatever its number of flat frames.
Toy: flight A 10 of 100 vs 20 of 100 (+10 pt), flight B 1 of 2 vs 0 of 2 (-50 pt) -> frame-weighted +8.8 pt, flight-equal -20 pt.

| weighting | grid - dpp0.5 (flat fail, points) | test |
|---|---|---|
| frame-weighted (published) | +3.03 | block interval [+1.30,+4.87] / [+1.43,+4.78] (audits 9 Dec, 25 Dec) |
| flight-equal, 27 flights with >= 1 flat frame | **+1.24** (median 0.00) | sign-flip, 100000 draws, two-sided **p = 0.201** |
| flights: dpp0.5 better / worse / tied | 11 / 3 / 13 | (sign test 11 vs 3: two-sided p = 0.057, not the registered test) |
| flight-equal, 18 flights with >= 20 flat frames (not registered) | +2.90 | - |

KILL MET: sign-flip p 0.201 > 0.05 -> grid minus dpp0.5 is printed as "not significant at flight level".

Why the two weightings differ: 13 of 27 flights have no flat fail under either rule (difference 0), and the three flights where
dpp0.5 is worse are small (30, 16 and 8 flat frames: -3.3, -6.3, -12.5 pt), so each weighs as much as oldtown/P001 (240 frames,
+3.75). The gain comes from 5 flights: oldtown P001 (49 vs 58), hospital P041 (40 vs 51), oldtown P007 (29 vs 40), oldtown P002
(0 vs 11), hospital P043 (22 vs 26) = 46 of the 55 frames gained. Consistent with the leave-4-flights-out interval [-0.17,+3.44].

Per flight (flat frames, dpp0.5 fails, grid fails, difference): results/audit/obj23_flight_equal_2026-12-30.json.
Recount: tools/recount_2026-12-30.py (counts, flight-equal mean, better / worse / tied agree).

# MAIN: oracle floor of the 4 board pickers on the 1813 flat frames (engineer 2026-12-21, dispatch 17:55 MAIN)
Diagnostic only, post hoc on the leaderboard frames (not a gate, not a selector).

**4-way floor = 150 of 1813 flat frames fail with ALL of dpp0.5, cube0.5, grid, sd. Kill line (> 152) NOT met, by 2 frames.**

- Flat frame = plane_frac >= 0.85; fail = no pose, > 25 cm or > 2 deg. Source: J2 row mirror, 31 flights, `tools/rep5_oracle_check.py`, per-flight counts in oracle_floor_2026-12-21.json.
- Marginals reproduce the board: dpp0.5 192, cube0.5 227, grid 247, sd 295 of 1813.

| both fail with dpp0.5 | count of 1813 | best switcher dpp0.5 + it |
|---|---|---|
| & grid | 172 | 172 = gate bar, 0 margin |
| & cube0.5 | 164 | 164 = 8 below bar |
| & sd | 174 | 174 |
| all four | 150 | 150 = 22 below bar |

- Headroom: 192 - 150 = 42 frames that some other picker rescues; gate needs 20 of them (48 %), with a perfect frame-level switcher only.
- Where: 4 flights hold 33 of the 42 (hospital P041 11, oldtown P001 9, oldtown P007 9, hospital P043 4); hospital P040 3, four flights 1-2, 22 flights 0.
- Reading: the switcher line stays alive on the letter of the kill, but a real selector must recover about half of an oracle's rescues from frame-only cues, concentrated in 4 flights; contaminated post hoc (same 1813 frames), needs untouched DEV flights.
- 20 of the 42 sit in the two MICRO flights (hospital P041 11, oldtown P001 9), so a MICRO screen sees about half the oracle headroom.

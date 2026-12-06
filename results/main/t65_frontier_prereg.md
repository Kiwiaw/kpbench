# T65 (d) fail-vs-ms frontier: pre-registration DRAFT (MAIN/SUB4, 2026-12-06, before any ms value is joined to a fail count)

- Frames: the 1813 board flat frames (31 flights, 2 deg / 25 cm line). Unit of independence: flight.
- Selectors x K: grid, cube0.5, sd, dpp0.5 (timed as dpplazy0.5, 0/60 pick mismatch, t65_step1b_2026-12-06.md) at K100; K200/K400 only where all 31 flights have rows (none today -> needs an Euler item, Kinga's yes).
- Cost: ms per frame for select + match + pose, estimators A and B (tools/f4_timing.py), from T65 step 2 (Euler); laptop proxies are not used.
- Endpoint: flat fail count. Equivalence: TOST with margin +/-18 frames (1 pt of 1813), alpha 0.05 per side, flight block bootstrap.
- Kill (dispatch 13:05 (d)): an equal-or-cheaper grid/cube config within 18 frames of dpp0.5 K100 (192, i.e. <= 210 fails) -> use case worded "hard-budget only".
- Status: DRAFT, nothing run; waits for T65 step 2 timings.

# T65 (d) fail-vs-ms frontier: pre-registration FINAL, K100 only (MAIN/SUB4, drafted 2026-12-06, finalised 2026-12-07 by the engineer before any ms value is joined to a fail count)

- Frames: the 1813 board flat frames (31 flights, 2 deg / 25 cm line). Unit of independence: flight.
- Selectors x K: grid, cube0.5, sd, dpp0.5 (timed as dpplazy0.5, 0/60 pick mismatch, t65_step1b_2026-12-06.md) at K100; K200/K400 only where all 31 flights have rows (none today -> needs an Euler item, Kinga's yes).
- Cost: ms per frame for select + match + pose, estimators A and B (tools/f4_timing.py), from T65 step 2 (Euler); laptop proxies are not used.
- Endpoint: flat fail count. Equivalence: TOST with margin +/-18 frames (1 pt of 1813), alpha 0.05 per side, flight block bootstrap.
- Kill (dispatch 13:05 (d)): an equal-or-cheaper grid/cube config within 18 frames of dpp0.5 K100 (192, i.e. <= 210 fails) -> use case worded "hard-budget only".
- Scope (7 Dec): K100 only. K200/K400 are NOT part of this read: board rows raco_<picker>_K{200,400}_same_lg exist on the laptop for 0/31 flights per selector (the 14-file K200/K400 dirs are FRESH gate runs, other frames); fetch list results/main/t65_fetch_manifest.json (needs VPN + Kinga's yes). A K200/K400 read later is a separate, labelled extension.
- Self-check before any contrast (tools/t65_frontier.py, 7 Dec): flat fail counts from committed K100 rows = board grid 247, cube0.5 227, sd 295, dpp0.5 192 of 1813 (18571 rows each): PASS 4/4. A future rerun that misses any count stops the read (handed to SUB2).
- Analyst read (next step): fail side as registered (TOST, kill) on the committed K100 rows; T65 1b timings attach to the 192/1813 row only if the SUB2 second-method pick-identity check holds (x/60 per K).
- Status: FINAL (K100). Nothing read; cost side still waits for the Euler e2e timings (T65 step 2 item 1).

# T64 plant ratio 0.70 / 0.64: second method (SUB2, engineer 2026-12-06, dispatch 13:15)

Verdict: **PASS** (2 methods agree to 4 decimals and exact frame counts).

- Why not T69: dispatch 13:05 asked to confirm the T64 ratio by "C45 point 1" (T69). C45 is the selection-timing audit (cube0.5 K100 select A 0.990 vs B 0.968 ms, 60 MICRO frames); it measures time, not the plant ratio, on other frames (60 vs 444). It cannot be a second method for T64; per the 13:15 kill that route is closed. Instead an independent recount was run.
- Method 1 (tools/n15_micro_upstream.py, 3 Dec): random swaps in the n15_rspread0.5 K400 picks, proxy recomputed, realised = after - before.
- Method 2 (tools/t64_ratio_recount.py, today): no swaps, no proxy; per frame k = min(m, non-hit picks, unpicked valid-depth hits), realised = k / 400. Rule (docstring, before the run): equal means to 4 decimals and equal frames-short counts.

| plant | frames | method 2 realised | method 1 | frames short (2 / 1) | ratio (2 / 1) |
|---|---|---|---|---|---|
| 0.020 | 444 | +0.0141 | +0.0141 | 159 / 159 | 0.70 / 0.70 |
| 0.050 | 444 | +0.0321 | +0.0321 | 193 / 193 | 0.64 / 0.64 |

Reading: the T64 shortfall (0.70 / 0.64 < 0.90 floor) is fully explained by how many swaps the MICRO pools can deliver; the ratio now has 2 agreeing methods. The T64 FAIL by its own rule stands (this audit confirms the number, it does not change the rule). MICRO proxy, [P] for anything beyond MICRO.

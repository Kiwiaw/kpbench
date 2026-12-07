# SUB2: second method for the T65 1b pick identity dpplazy0.5 = dpp0.5 (engineer 2026-12-07, ticket T74)

Gist: PASS. The lazy dpp path picks the same points as the board dpp0.5 on 60/60 MICRO frames at K100 and at K400, by a second method. The T65 timings may sit on the 192/1813 board row.

- Method 1 (6 Dec, tools/t65_step1b.py): index sets + index order -> 0/60 differ at K100 and K400.
- Method 2 (today, tools/t65_pick_identity2.py): per frame, sorted (u, v, depth) of the picks compared as float arrays, plus a sha1 of those bytes.
  - K100: coordinate-identical 60/60, sha1-identical 60/60, 100 picks per frame.
  - K400: coordinate-identical 60/60, sha1-identical 60/60, 400 picks per frame.
- Self-test: one pick replaced by an unpicked candidate -> caught 60/60 at each K (the check can fail).
- Frames: the same 60 MICRO flat frames as tools/f4_micro_proxy.py (evenly subsampled from splits.json micro).
- Kill (dispatch 7 Dec): any frame differs at either K -> not met.
- Caveat: run on the laptop working tree, which carries uncommitted pickers.py additions (dppx, dppz, dpp_greedy_kernel); they add new pickers only and do not change the dpp / dpplazy code paths (git diff checked). 60 MICRO frames, not the 1813 board frames: the identity is shown on MICRO and assumed for the board (same code, deterministic).

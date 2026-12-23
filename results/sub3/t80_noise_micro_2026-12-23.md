# T80 eligibility arm + larger noise on MICRO (engineer 2026-12-23, dispatch 21:35 SUB3)
Screening only: MICRO = 393 flat queries (oldtown/P001 + hospital/P041), laptop GPU, LightGlue, K100, same map. 2 flights: no sign test, no verdict for the paper.

## Written before any number (kill lines from dispatch 2026-12-23T21:35)
Arms, in run order (tools/t80_elig_micro.py; only the picker sees the mask and the noise, map points and scoring use the true depth):
1. Eligibility arm `el0.3s<k>+nz0.05s<k>+dpp0.5`, k = 1, 2, 3: per (flight, frame) a random 30 % of the candidates with depth are hidden from the
   picker (depth reads as missing; draw seeded [1000 + k, crc32('<flight>/<frame>')], independent per frame), the other 70 % carry independent
   5 % depth noise (seed k); dpp0.5 spreads over the remaining candidates only.
   Matched control `el0.3s<k>+sd`: first K by score among the SAME remaining candidates, no spread (the control missing in the MegaDepth MVS-depth run).
2. `--seed` in kpbench.run (PnP RANSAC seed, tag s<k>): seed 0 must reproduce a stored row exactly, the same seed twice must be identical.
3. Structured error at r = 0.20: `nz0.2f+dpp0.5` (smooth field), `nz0.2b+dpp0.5` (per-frame scale bias), 1 run each.
4. Independent noise at r = 0.10: `nz0.1s<k>+dpp0.5`, k = 1, 2, 3 (seed 0 = the 21 Dec run, 99 fails).
Read: flat fails of 393 and rep5 per arm next to clean dpp0.5 90 / 0.3590, pixel DPP 109 / 0.2927, grid 115 / 0.3031, r 0.05 seed range 91-101.

KILL:
- Eligibility: mean over the 3 seeds of the eligibility arm >= 109 fails (pixel DPP), OR mean >= the mean of its own no-spread control
  -> the 3D gain needs dense valid depth; SUB4 states that limit and MVS-style sparse depth leaves the use case.
- r 0.20 structured: either arm >= 109 fails -> tolerance is quoted as r <= 0.05 only.
- r 0.10 seeds: any seed (0-3) reaches 109 -> same.
Not a kill, noted in advance: hiding 30 % at random is the mild form of sparse depth (MVS holes are spatially clustered, e.g. whole textureless
walls); a pass here does not clear clustered holes.

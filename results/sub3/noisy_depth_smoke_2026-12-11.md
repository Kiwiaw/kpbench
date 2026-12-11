# SUB3 noisy-depth smoke (11 Dec 2026; prereg results/sub3/noisy_depth_prereg_2026-12-11.md)

Verdict: PASS, noise reaches the picker. At r = 10 % no frame keeps identical picks (kill not met); r = 0 gives the noise-free picks on 393/393 frames (wrapper adds nothing by itself).

dpp0.5, K100, cached RaCo candidates of the 2 MICRO flights (393 query frames), pick overlap with the noise-free picks (share of the 100 picks kept). No fail number (no flight data on the laptop).

| flight | r = 1 % | r = 5 % | r = 10 % | frames identical at 10 % |
|---|---|---|---|---|
| oldtown/P001 (240) | 0.896 (min 0.70) | 0.817 (min 0.63) | 0.786 (min 0.61) | 0 |
| hospital/P041 (153) | 0.820 (min 0.64) | 0.754 (min 0.58) | 0.722 (min 0.53) | 0 |

Note: already 1 % depth noise swaps 10-18 % of the picks, so the full run will test a real perturbation even at the smallest level.
Tool tools/noisy_depth_smoke.py, numbers results/sub3/noisy_depth_smoke_2026-12-11.json.
Left: the `nz<r>+dpp0.5` picker string for kpbench.run (not added today: kpbench/pickers.py has uncommitted W6 work from another session), then the 3-arm board item (8.3 GPU-h [P]) in the next ask.

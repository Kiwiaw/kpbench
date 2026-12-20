# T80 item B part 2: estimated-depth path end to end on MICRO (engineer 2026-12-20, dispatch 13:15 SUB3)
Pipeline check only; MICRO (2 flights, 393 flat queries) gives no verdict.

**Result: path works, the predicted depth reaches the picks, kill not met.** Item B is release-ready on the code side.

- **Maps:** new `tools/estdepth_maps.py` (tag da2s = Depth Anything V2 metric, ViT-S, Virtual KITTI head = the "Metric Outdoor Small" model named in the 19 Dec spec; the checkpoint was already on the laptop in ETH_lab/local_tools/da2, nothing downloaded). 883 + 589 = 1472 maps, float16 at image size, written next to the flight data (`<flight dir>/estdepth_da2s/`, about 0.9 GB on the laptop), 79 s + 50 s on the laptop GPU (~90 ms/frame; the spec's 25 ms/frame Euler guess may be optimistic: at 90 ms the 46.5k board frames would be ~1.2 GPU-h, item B 6.0 -> ~6.7 GPU-h [P], night 2 with T75: 6.7 + 4.9 = 11.6 <= 12, still fits).
- **evaluate** (`python -m kpbench.evaluate --picker edda2s+dpp0.5`, MICRO, K100, lg): flat fail 23.155 % vs dpp0.5 22.901 % (1 frame of 393), rep5 0.3508 vs 0.359, on-plane 0.8565 vs 0.8396.
- **Picks reach** (`tools/estdepth_micro_check.py`, cached candidates, K100): pick overlap with true-depth dpp0.5 0.832 (min 0.62) on oldtown/P001, 0.713 (min 0.58) on hospital/P041; identical frames 1 / 240 and 0 / 153. Kill "picks identical to ground-truth depth picks" not met.
- **How wrong is the predicted depth after median alignment:** median per-frame relative error 0.100 (p90 0.219) oldtown, 0.240 (p90 0.479) hospital. So the da2s arm sits between the prereg's r 0.10 and r 0.20 noise arms; on indoor hospital the outdoor head is worse (expected; reviewers may ask for an indoor head on indoor flights).

Left for T80: the temporal (flight-consistent) error arm prereg (dispatch step 2), then the Euler run of items A + B.

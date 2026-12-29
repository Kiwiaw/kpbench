# On-plane share of the picks, dpp0.5 vs cube0.5, MICRO, 29 Dec 2026: SCREENING

Rule fixed first: results/main/kill_lines_2026-12-29.md. Script: `python tools/eng_2026-12-29.py onplane` (save-picks rows of 27 Dec, no compute).
MICRO = 393 flat queries, 2 flights, RaCo, K100. Two flights = screening, no verdict.

On-plane share of a frame = picks within 30 cm of the frame's dominant plane / picks with depth (bench.onplane).
Toy: 100 picks with depth, 82 within 30 cm of the plane -> 0.82.

| rule | mean on-plane share (393 flat frames) |
|---|---|
| grid | 0.9151 |
| score ranking (sd) | 0.9029 |
| dpp0.5 | 0.8396 |
| cube0.5 | 0.8034 |

dpp0.5 minus cube0.5, per frame: +0.0362, 20-frame block bootstrap [+0.0198, +0.0543] (10000 draws); dpp0.5 higher on 183 frames,
cube0.5 higher on 65, equal on 145. Per flight: hospital/P041 +0.0758, oldtown/P001 +0.0110. 0 undefined frames.
The two map-setting files give the same number (query picks do not depend on the map): check passed.

KILL NOT MET (|d| = 0.036 >= 0.01): the number is evaluable for the first time since 4 Nov and the two rules differ.

What it says and does not say:
- Both 3D rules put FEWER picks on the dominant plane than grid or score ranking (0.84 / 0.80 vs 0.92 / 0.90): they move about
  8 to 12 picks of 100 off the plane.
- cube0.5 moves MORE picks off the plane than dpp0.5 (about 20 vs 16 of 100), yet dpp0.5 has fewer flat fails (92 vs 101 ret10,
  169 vs 173 past4) and higher rep5. So "more off-plane picks = fewer fails" does not hold between these two rules; the
  off-plane share alone is not the mechanism behind dpp0.5's lead over cube0.5.
- The effect sits mostly in one flight (hospital +0.076, old town +0.011); with 2 flights no interval over flights is possible.

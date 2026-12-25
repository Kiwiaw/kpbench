# Second-method recount of the tier-1 note: tolerance (written 2026-12-25 before the script is run; dispatch 18:25 SUB2, T97)

Checked note: `results/audit/tier1_grid_vs_score_2026-12-23.md` (first method: `tools/tier1_grid_vs_score.py`).
Second method: `tools/tier1_second_method.py`, a new script that imports neither that tool nor `kpbench.stats`, reads only the committed
board rows (`results/runs/raco_{sd,grid,dpp0.5}_K100_same_lg`, 31 flights, K100, LightGlue, `same` map) and `results/labels`.
It resamples by multinomial weights (not by index draws), 20000 draws, seed 20261225, so it shares no random numbers with the first method.

Tolerance, fixed now:
- counts exact: 295 / 247 / 192 of 1813 flat fails, 90 / 72 of 1112 without the 4 flights, discordant frames 70 / 22 / 225;
- every interval end within 0.10 pt of the note: tier 1 (sd - grid) full board [+1.14,+3.89], without 4 flights [-0.16,+3.40] (whole flights)
  and [+0.09,+3.41] (20-frame blocks); tier 2 (grid - dpp0.5) [+1.43,+4.78] (blocks), without 4 flights [+0.14,+4.06] (whole flights).

KILL (SUB2 FAIL): any count off by >= 1 frame, or any interval end off by > 0.10 pt, or the whole-flight leave-4-out lower end of tier 1
above 0 -> the tier-1 verdict is suspended, the question to Kinga is withdrawn, ed. 59 prints "under audit".

Sensitivity line, labelled, cannot change the verdict: a non-bootstrap flight-level interval for the two leave-4-out contrasts
(ratio estimator, cluster-robust variance over flights, t with flights - 1 degrees of freedom).

Fill-arm no-op check (only if time remains; result in `results/audit/t80_recount_2026-12-25.md`): from the saved 24 Dec rows, the three
hidden sets must give different picks or per-query rows and the recount must give 95 / 95 / 95. KILL: rows identical across the three
sets, or mask not applied -> fill arm void.

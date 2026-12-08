# SUB1 candidate 13: per-frame inlier count n_inl, pre-registration (engineer 2026-12-08, dispatch 13:09 SUB1)

Committed before any T73 R1 value is read (R1 = SUB3 discordant-frame probe, results/sub3/discordant_probe_prereg.md).
No scoring in this commit.

## Candidate
- 13 = n_inl, LightGlue inliers of the PnP-RANSAC pose per query (committed run-row column 7), direction + (more inliers = better), no-pose fill 0.
- Rules 1-3 unchanged from results/sub1/prereg.md (kpbench.sub1_prereg); K100 AND K400 both mandatory, no pass verdict before both.

## Rule 1 is degenerate for this candidate (found while writing, before any value)
Rule 1 asks the metric to add over inlier count: kpbench.sub1_ferranti fits fail ~ log(1 + n_inl) as the base model
(MODELS['count']). Candidate 13 IS that base predictor, so base + candidate adds only the raw-vs-log term: dAUROC ~ 0 by
construction. Under the unchanged rules candidate 13 cannot pass rule 1, whatever R1 shows.
Consequence registered now: candidate 13 is VOID BY CONSTRUCTION under rules 1-3. It is not scored. Reviving it needs a
new rule 1 (e.g. "adds over nothing": AUROC of n_inl alone vs a fixed floor), which is a new prereg and a decision for
Kinga / Fable, not the engineer. SUB1 stays KILLED at 0/12 in either R1 outcome.

## Activation clause (kept for the record)
Activation = T73 R1 beats its mirror control (definition below). Because of the rule-1 degeneracy, activation changes
nothing for SUB1; it only decides the T73 R2 line in the consolidated Euler ask.

## Mirror control for T73 R1 (registered here, before the R1 read; the 6 Dec prereg names the reverse set as a count only)
- M (mirror set) = grid success AND dpp0.5 fail, same frames, rows and success rule as D.
- Mirror contrast per flight = median delta over M minus median delta over S (delta = n_inl(dpp0.5) - n_inl(grid)); flights
  with < 3 M frames excluded and counted. Same CI (flight block bootstrap, seed 0, 10 000 draws) and two-sided sign test.
- R1 signal line: yes = R1 CI lower bound > 0 AND mirror point estimate <= 0 (the inlier gap flips with the winner);
  underpowered = fewer than 10 flights kept for R1; no = anything else.

# T33 / T59 read-out script: self-test and dump format check (SUB1, 2026-11-29). Tooling only, no SUB1 metric reopened.

Script: tools/t33_readout.py. Column spec: results/sub1/t33_readout_spec.md.

## Synthetic self-test (2 arms x 4000 queries, planted values)

| arm | planted off | read off | planted dspan | read dspan | planted spread (mean of narrow, wide) | read spread | planted n_inl | read | planted T59 d pt | read d | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 0.20 | 0.2000 | 0.80 | 0.8000 | 0.3750 | 0.3750 | 40 | 40 | +20 | +20.05 | PASS |
| B | 0.40 | 0.4000 | 0.80 | 0.8000 | 0.6000 | 0.6000 | 40 | 40 | +0 | +1.50 | PASS |

Self-test: PASS (rule: off and spread exact, dspan within 0.01, n_inl exact, T59 d within 3 pt of the planted gap, hull toy = 0.5).

## Dump format check (counts only; placeholder poses, so no value is printed or kept)

hospital/P041 dpp0.5 K100 lg, placeholder poses: 530 queries read, off present 530, dspan present 530, with >= 6 inliers 524, spread in [0, 1] 524 of 524, all 4 columns 524 of 524, T59 bins filled 4 of 4, dropped from T59 6

Dump check: PASS

# N15 sensitivity with the plant upstream of the statistic (T64 step 5, engineer 2026-12-03, dispatch 13:20 SUB3) [P] MICRO proxy

Gist: by the rule written before the run this is a **FAIL**: the recovered shift is 70 % (plant 0.020) and 64 % (plant 0.050) of the nominal plant, below the 90 % floor. The cause is the plant, not the read-out: on many MICRO frames there are not enough unpicked matched candidates to swap in, so the picks only carry +0.0141 / +0.0321, and the read-out returns exactly that (recovered / realised = 1.00 to 4 decimals). Both nulls are clean. So: the statistic is faithful end to end, but a 0.050 effect cannot be fully planted through the picks on MICRO.

## Rule (in tools/n15_micro_upstream.py docstring before the run; dispatch kill)
- Plant in the picks, not the proxy: per frame, swap m = round(p x 400) of n15_rspread0.5's non-hit picks for unpicked hit candidates (valid depth), recompute the proxy from the edited picks (same hit mask), run tools/n15_readout.readout unchanged.
- PASS needs recovered G_layout shift >= 90 % of the nominal plant at p = 0.020 and 0.050, the neutral swap (20 non-hits -> 20 other non-hits) within +-0.001, and the n15_random vs second-draw null within +-0.001.
- Dispatch kill: recovered < 90 % or a null beyond +-0.001 -> item 3 is not read as chance-corrected; ed. 39 keeps the raw K400 rep5 [+0.095, +0.118].

## What ran
`python tools/n15_micro_upstream.py --cache <kpbench>/cache` in a clean worktree of 8202a083 (local uncommitted pickers.py edits not used); 4.5 min on the laptop. 6 MICRO cache flights, stride 10, K400, n 444 frames; all 8 arms give 400 distinct valid-depth picks on 444/444 frames. rep5 proxy as in step 4 (mutual-NN descriptor match in frame f+1 within 5 px; not bench rep5).

## Result

| plant | nominal | realised in picks (mean) | frames short of nominal | recovered G_layout shift | recovered / nominal | (G_claim - G_layout) shift | 95 % block CI of the arm shift | check |
|---|---|---|---|---|---|---|---|---|
| p 0.020 | 0.020 | +0.0141 | 159 of 444 | +0.0141 | 0.70 | -0.0141 | [+0.0131, +0.0150] | FAIL (< 0.90) |
| p 0.050 | 0.050 | +0.0321 | 193 of 444 | +0.0321 | 0.64 | -0.0321 | [+0.0296, +0.0345] | FAIL (< 0.90) |
| neutral swap | 0 | +0.0000 | 0 | +0.0000 | n/a | +0.0000 | [+0.0000, +0.0000] | ok |
| null n15_random - random2 | 0 | | | +0.0001 | | | [-0.0014, +0.0015] | ok |

Clean read (same as step 4): G_claim -0.0049, G_layout +0.0210, G_claim - G_layout -0.0259.

## Reading
- Recovered = realised in every row: whatever enters the picks reaches G_layout and (G_claim - G_layout) one to one, with the sign right. That is the sensitivity step 4 could not show.
- The shortfall is deliverability: MICRO pools have few matched candidates (clean proxy about 0.14 = about 56 of 400 picks), so on 159 / 193 of 444 frames the pool runs out of spare hits before m swaps. A post hoc read on only the fully planted frames is not made (not in the rule).
- Verdict by the rule: FAIL -> per the dispatch kill, item 3 is not read as chance-corrected until a re-dispatch decides otherwise; ed. 39 keeps the raw K400 rep5 [+0.095, +0.118]. Open question for the dispatcher: whether "recovered" should be judged against the realised plant (1.00) instead of the nominal one; this note does not change the rule after the fact.

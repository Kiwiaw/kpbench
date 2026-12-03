PASS: T59 null calibration 2/50 and the post-FREEZE job arithmetic reproduced by a second method (engineer 2026-12-03, dispatch 13:20 SUB2)

# Second method for the T59 null calibration + job list sums

Gist: independent code gets the same 2 of 50 null CIs excluding 0 (seeds 27 and 32, both below 0), 2 of 49 without seed 1, null mean -0.16 pt. A second, independent bootstrap draw stream flags the same 2 seeds. The item sums 4.3 and 10.3 GPU-h hold.

## Method (tools/t59_null_recount.py)
- Same synthetic null worlds as tools/t59_null_calib.py (generator t59_readout.synth_flight + load, unchanged; these are the data, not the method).
- New code for the statistic and the CI: each bootstrap draw becomes per-flight count weights (flights drawn [0, 0, 5] -> w0 = 2, w5 = 1) instead of concatenated rows; weighted bin median; weighted fail shares; a hand-written linear percentile. Unit checks: weighted median = np.median of the duplicated list on 200 random cases; percentile = np.percentile.
- Part A: the read-out's draws (rng(0), 10000) as weights -> must equal the first method. Part B: independent draws (rng(20261203), 10000) -> bootstrap-noise check.
- Run: `python tools/t59_null_recount.py --seeds 50` (laptop, about 30 min).

## Result

| quantity | first method (results/sub1/t59_null_calib_2026-12-02.md) | second method A | second method B |
|---|---|---|---|
| seed 1 (self-test) d, CI | +0.50 [-1.53, +3.36] | +0.498 [-1.527, +3.364] | [-1.532, +3.379] |
| CIs excluding 0 | 2 of 50 (seeds 27, 32, both < 0) | 2 of 50 (27, 32) | 2 of 50 (27, 32) |
| without seed 1 | 2 of 49 | 2 of 49 | - |
| null mean d | -0.16 pt | -0.162 | (same d) |
| sd / min / max / median of d | 1.06 / -2.38 / +1.71 / -0.10 | 1.056 / -2.377 / +1.714 / -0.099 | |
| seed 27, seed 32 CI | not printed in the note | [-3.463, -0.461], [-3.881, -0.571] | [-3.468, -0.402], [-3.849, -0.527] |

## Job list arithmetic (results/main/postfreeze_job_spec_2026-12-01.md, frozen list 2026-12-02)
- Per-arm basis: about 2.0 GPU-h per arm on FRESH-1 [P]. Item 3 = 2 arms (n15_random, n15_rspread0.5) x 2.0 = 4.0. Item 4 = 3 arms (dpp0.5, cube0.5, dpp2d120a1) x 2.0 = 6.0. Item 1 = 0.3, item 5 = 0 (CPU).
- Items 1, 3, 5 = 0.3 + 4.0 + 0 = **4.3**; plus item 4 = 4.3 + 6.0 = **10.3** <= 12. Both match the dispatch.

## Verdict
PASS: the 2/50 = 4.0 % null rate now has 2 methods; the dispatch condition "SUB2 recount PASS" for the item-4 submit is met. Catch (unchanged): 2 of 50 has an exact 95 % binomial interval of about 0.5-14 %, one synthetic world only.

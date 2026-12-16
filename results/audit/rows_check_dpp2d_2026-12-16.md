# Row check: 2026-11-04 gate dpp2d120a1 vs dpp0.5 (FRESH-1, K100) (engineer 2026-12-16, dispatch 13:10 SUB2)

Question (dispatch): are the per-frame rows behind +2.75 [+1.08, +4.90] on the laptop? No number recomputed here.

| arm | path | flights | rows (queries) | other files |
|---|---|---|---|---|
| dpp0.5 | results/runs/raco_dpp0.5_K100_same_lg_g-dpp2d120a1-fresh | 14 | 13440 | meta.json |
| dpp2d120a1 | results/runs/raco_dpp2d120a1_K100_same_lg_g-dpp2d120a1-fresh | 14 | 13440 | meta.json |

- Rows are LOCAL: no fetch needed, no Euler, 0 GPU-h. The dispatch kill ("neither local nor fetchable -> NOT AUDITABLE") is not met.
- 14 flight files, not the "8 expected from 3/5": the gate split is 3 better / 5 worse / 5 tied = 13 flights with flat frames, plus 1 flight with 0 flat frames (r30 table, 2075 flat).
- The second-method recompute the dispatch asks for already exists: results/audit/r30_dpp2d_fresh1.md (engineer 2026-11-12, commit 996503dc), independent code (no kpbench.gate / stats import), 12 / 12 PASS: 119 vs 62 of 2075 flat, +2.75 [+1.08, +4.90] block CI seed 0, flight-cluster [+0.05, +5.58], sign p 0.8555, rep5 -0.0833 n 2063.
- So +2.75 is 2-method at table + row level since 12 Nov; the [P] tag on it in STATE / dispatch is stale. Analyst item "2-method recompute of +2.75" is already done; what is not on file is a recount by a third, analyst-side path, which no rule requires.

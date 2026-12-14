# obj2 pool self-test, round 2: coverage + 1.2 pt drop (14 Dec 2026, dispatch 2026-12-14T13:11 MAIN)

**Result:** PASS by the dispatch rule, with the null at the edge.
- Null coverage of the 95 % CI: 0.920 and 0.955 over 200 sets (rule 0.92-0.98).
- Planted 1.2 pt pooled drop: found in 200/200 sets (keep 0.80 and 0.70), and in 197/200 (0.985) when the effect is uneven across flights.
- Synthetic data only; no real rows, no gate verdict.

Rule (fixed in the dispatch before this run): KILL if null coverage is outside 0.92-0.98, or any planted 1.2 pt case is found in fewer than 80 % of sets.

| case | keep | per-flight effect | true pt | mean diff pt | coverage | found (hi95 < 0) |
|---|---|---|---|---|---|---|
| null | 0.80 | - | 0.00 | +0.009 | 0.920 | 0.045 |
| null | 0.70 | - | 0.00 | -0.011 | 0.955 | 0.020 |
| drop 1.2 pt | 0.80 | even | -1.20 | -1.183 | 0.920 | 1.000 |
| drop 1.2 pt | 0.70 | even | -1.20 | -1.210 | 0.965 | 1.000 |
| drop 1.2 pt | 0.70 | uneven (0 to 2x) | -1.20 | -1.151 | 0.940 | 0.985 |

How it was set up:
- Same synthetic pool as 13 Dec (results/main/pool_selftest_2026-12-13.md): stratum A 31 flights / 1813 frames at 10.6 %, stratum B 13 flights / 2075 at 2.99 %.
- 1.2 pt of the pooled 6.53 % = 18.4 % relative drop in each half.
- "Uneven": each flight's relative drop = 18.4 % x (1 + u), u uniform in [-1, 1], so 0 % to 37 % per flight (capped at 1 - keep). This answers the 13 Dec catch (same drop on every flight made power look too good).
- 200 sets per case, 1000 bootstrap draws each. Command: `python tools/pool_selftest.py --d14` -> results/main/pool_selftest_2026-12-14.json.

**Catch**
- Coverage 0.920 for null keep 0.80 sits exactly on the rule's lower edge. A 1000-set rerun (descriptive, not the rule) gives 0.937 for both keep values, one-sided false alarms 3.8 % and 3.2 %.
- So the stratified CI is slightly too narrow (about 94 % instead of 95 %), likely because stratum B has only 13 flights as blocks. The one-sided gate error stays under 5 %.

Next: SUB2 second reader re-runs these cases (T81 done-when); the real-pair positive control (cube0.5 vs dpp0.5) stays with the analyst.

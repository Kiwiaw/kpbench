# T97: independent recount of the MICRO rows of 23-26 Dec + past-4 map check (26 Dec 2026)

Second source: `tools/t97_micro_recount3.py` reads only the per-frame rows (err_cm, rot_deg) of results/eval/micro and counts
fail = no pose, > 25 cm or > 2 deg itself (no kpbench.stats, no summary field). Output results/audit/micro_recount_2026-12-26.json.
All rows: MICRO, 393 flat queries, K100, LightGlue, laptop GPU. Kill: a recount off by >= 1 frame freezes the row.

| row | map | printed | recount | off | code commit |
|---|---|---|---|---|---|
| grid | old / ret10 / past4 | 115 / 123 / 187 | 115 / 123 / 187 | 0 | cc3e5a71 |
| sd | old / ret10 / past4 | 134 / 143 / 195 | row file missing / 143 / 195 | - / 0 / 0 | cc3e5a71 |
| dpp0.5 | old / ret10 / past4 | 90 / 92 / 169 | 90 / 92 / 169 | 0 | cc3e5a71 |
| T80 filled depth (hidden sets 1-3) | ret10 / past4 | 99.3 / 164.0 | 100, 98, 100 / 164, 165, 163 | 0 | 21373be5 |
| T80 no map point (hidden sets 1-3) | ret10 / past4 | 113.3 / 187.0 | 113, 109, 118 / 190, 187, 184 | 0 | 21373be5 |
| T80 pixel DPP dpp2d120a1 | ret10 / past4 | 125 / 177 | 125 / 177 | 0 | 21373be5 |
| T75 random of top 200 (seeds 0-2) | ret10 / past4 | 189.0 / 243.3 | 191, 184, 192 / 243, 239, 248 | 0 | 21373be5 |
| cube0.5 (tonight) | ret10 / past4 | 101 / 173 | 101 / 173 | 0 | 6e0819c3 |
| ssc (tonight) | ret10 / past4 | 127 / 204 | 127 / 204 | 0 | 6e0819c3 |
| dpp0.5 raw reproduction (tonight) | ret10 | 92 | 92 (25 Dec row; tonight's run printed 92, not saved) | 0 | 6e0819c3 |
| dppsv0.5 (tonight) | ret10 / past4 | 143 / 195 | 143 / 195 | 0 | 6e0819c3 |
| dpp0.5a0.5 (tonight) | ret10 / past4 | 91 / 166 | 91 / 166 | 0 | 6e0819c3 |

Result: 25 of 26 counts recounted, all exact, no kill. One count cannot be recounted: **sd on the old map (134)** has no saved
row file (results/eval/micro/raco_sd_K100_lg.json.gz is absent), so 134 stays "one source"; it is a diagnostic-map number.
Extra check: dppsv0.5 rows are identical to the sd rows on 393 of 393 frames in both settings.

## Past-4 map check (from scratch: multiples of 10 below the query, the 4 largest, vs kpbench.mapmodes)
| flight | queries | exactly 4 past keyframes | fewer (query before the 5th keyframe) | any keyframe at or after the query | more than 4 | differs from the from-scratch list |
|---|---|---|---|---|---|---|
| oldtown/P001 | 240 | 231 | 9 | 0 | 0 | 0 |
| hospital/P041 | 153 | 146 | 7 | 0 | 0 | 0 |

No kill: no future keyframe, never more than 4, and fewer than 4 only where fewer than 4 earlier keyframes exist (16 of 393
queries, at the start of the two flights). Those 16 queries see a smaller map: any past4 number should say "377 of 393 with a full 4-keyframe map".

Limits of this audit: it recounts from the same saved rows (a counting check, not a re-run on a second device), and the
intervals / paired tests are out of scope because tonight's notes print none.

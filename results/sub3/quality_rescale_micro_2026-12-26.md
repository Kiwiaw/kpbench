# SUB3: does dpp0.5 depend on the scale of its quality term? (26 Dec 2026)

MICRO, 2 flights, 393 flat queries, K100, LightGlue, screening, no verdict. Kill line and transform list committed first
(results/main/kill_lines_2026-12-26.md, 6e0819c3). Script `tools/t99_micro_arms.py`. Rows recounted exactly (results/audit).

dpp0.5 picks the set that maximises volume (spread in 3D, kernel 0.5 m) times quality. Its quality is
q = exp(-alpha * rank / 100): a function of the RANK of a candidate, never of the detector's score value.
Toy: alpha 1 -> rank 0, 100, 300 give 1.00, 0.37, 0.05; alpha 0.5 -> 1.00, 0.61, 0.22.

| arm | quality q | ret10 fails | past4 fails | minus grid (123 / 187) | rep5 | mean rank of picks |
|---|---|---|---|---|---|---|
| raw `dpp0.5` | exp(-rank / 100) | 92 (reproduces 25 Dec) | 169 (25 Dec row) | -31 / -18 | 0.359 | 125 |
| flatter `dpp0.5a0.5` | exp(-rank / 200) | 91 | 166 | -32 / -21 | 0.339 | 178 / 192 |
| score value `dppsv0.5` | s / max s | 143 | 195 | +20 / +8 | 0.317 | 50 |
| sd (strongest, reference) | - | 143 | 195 | +20 / +8 | 0.317 | 50 |

- Flatter temperature: moves dpp0.5 minus grid by 1 and 3 frames. No kill. rep5 falls 0.359 -> 0.339, so it is not a tune family.
- Score value: **KILL met on its letter** (sign change in both settings). The arm returns exactly the strongest 100 points:
  393 of 393 rows identical to sd in both settings. RaCo scores fall so fast with rank that the quality term swamps the
  spread term, and the determinantal picker turns into score order.

What this means (screening, one mechanism, not a verdict):
1. The board picker is invariant to ANY order-preserving rescaling of the detector score by construction, because it only
   reads the rank. A reviewer's "your result depends on how the score is scaled" does not apply to dpp0.5 as defined.
2. The claim IS tied to the rank form of the quality. "A DPP with the detector score as quality" does not spread at all on
   RaCo. The paper text must define q by rank and say that the score-value form collapses to score order (143 / 195).
3. Inside the rank form the temperature barely matters between alpha 0.5 and 1 (1 to 3 frames, inside MICRO noise).

Open (not run): a second detector with a flatter score curve; the sharper temperature (dropped tonight by the dispatch).

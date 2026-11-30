# F3 second method + P006 recount (SUB2, T66, 2026-11-30) [T]

Gist: a second, independent code path reproduces every leave-one-flight-out Holm value of F3 and the FRESH-1 P006 counts. PASS.

Method 2 (kpbench.audit C42, C43) vs method 1 (tools/f3_lofo.py):
- rows: `audit.run_rows` (flight list from `data.FLIGHTS`) vs own directory listing
- fail rule: `stats.fail_flags` (no pose, > 25 cm, > 2 deg) vs own inline rule
- sign-flip p: all 2^n sign patterns enumerated at once in numpy vs exact convolution of sums
- FRESH flights: `FRESH_set.json` list, flat n checked per flight against its `per_flight` table vs run directory listing

## C42: leave-one-flight-out Holm (K100 board, C41 family)

- 102 Holm values compared (27 removals x 3 flat members + 21 for very flat): all equal the F3 table to 3 decimals.
- Ranges: vs grid 0.012-0.037, vs sd 0.008-0.030, vs cube0.5 0.012-0.154, very flat vs cube0.5 0.018-0.209.
- Kill (any removal lifts vs grid to >= 0.05): NOT met.
- Mutation test: one planted Holm value 0.03662 -> 0.03762 in a copy of the F3 table -> C42 FAIL. So the check can fail.

Why 27 flights on a 31-flight board: 4 board flights have 0 frames at plane_frac >= 0.85, so they add nothing to a flat comparison
(toy: a flight with 0 flat frames has diff 0, and a sign-flip test drops zero diffs anyway).

## C43: FRESH-1 flat, dpp0.5 vs cube0.5 K100

| set | flat n | dpp0.5 fails | cube0.5 fails | note |
|---|---|---|---|---|
| all 13 flights with flat frames (14 in FRESH-1) | 2075 | 62 | 95 | -1.59 pt |
| hospital_easy/P006 | 237 | 14 | 32 | -18 of the -33 gap = 55 % |
| without P006 | 1838 | 48 | 63 | -0.82 pt, p2 0.1016 |

- dpp0.5 counts are identical on a second FRESH dpp0.5 run (g-dpp0.317a1.6-fresh) on every flight.
- Flat n per flight equals FRESH_set.json on all 14 flights.

## Laptop audit 2026-11-30 (checks that need no flight data)

C1 C2 C6 C7 C8 C9 C11 C14 C15 C24 C39 C40 C42 C43 PASS; C37 and C41 WARN (known: rep5 note; vs cube0.5 Holm 0.077 not significant); C10 INFO; 0 FAIL.
Not run (need flight folders or Euler): C3 C4 C5 C12 C13 C23 C25 C36 C38.

Consequence: the vs-grid / vs-sd robustness line and the P006 numbers move from [P] to [T].

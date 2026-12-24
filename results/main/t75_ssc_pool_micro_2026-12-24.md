# T75 pool-matched SSC on MICRO (engineer 2026-12-24, dispatch 17:20 MAIN)
Screening only: MICRO = 393 flat queries (oldtown/P001 + hospital/P041), laptop GPU, LightGlue, K100, same map. Not a board result.

## Written before any number
Why: the registered SSC arm (`ssc` = pool 2000) takes points at mean candidate rank 539 vs grid 85 (23 Dec check), so its loss mixes
"square covering" with "weak points". A pool-matched arm separates the two.
Pool rule (uses no pose result): on the 20 MICRO frames of results/main/t75_ssc_check_2026-12-23.md compute the mean candidate rank of the
picks of `ssc1p<P>` for P in {200, 300, 400, 600, 800}; take the P whose mean rank is closest to grid's on the same frames (85); tie -> the
larger pool. P is written below BEFORE any fail count exists (tools/t75_ssc_pool.py rank).
Then run `ssc1p<P>` and `ssc1p2000` (= the registered arm) on MICRO: flat fails of 393, rep5, hull share, next to grid 115, pixel DPP 109,
dpp0.5 90.

KILL: ssc1p<P> > 115 flat fails of 393 -> no board arm; the MICRO pair is a screening footnote ("SSC loses to grid at matched pool too").
ssc1p<P> <= 115 -> one informational arm is added to the held item Qx-n19-board (outside the read-out rule; registered arm `ssc` and its
kill, ssc <= 210 of 1813, unchanged).

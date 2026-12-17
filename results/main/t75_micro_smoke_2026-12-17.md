# T75 MICRO smoke re-check: ssc + n15_random at K100 (engineer 2026-12-17, dispatch 13:20 SUB4)

Verdict: PASS, kill not met. Both controls give K distinct valid picks on 393/393 cached MICRO frames (0 % short vs the 5 % kill).

| picker | frames | K distinct valid picks | deterministic | picks per frame |
|---|---|---|---|---|
| ssc (= ssc1p2000) | 393 | 393/393 | 393/393 | 100-100 |
| n15_random | 393 | 393/393 | 393/393 | 100-100 |
| dpp0.5 (reference) | 393 | 393/393 | 393/393 | 100-100 |

- Command: `python tools/n19_smoke.py --frames 393` (the 7 Dec run used 60 frames: 60/60 for all three).
- Earlier checks still hold: n15_random is score-blind (80/80 identical under score permutation), 'ssc' = 'ssc1p2000' 80/80 (13 Dec).
- Row schema (fail, rep5, hull) needs flight images and poses: Euler only. The laptop has cached candidates only.
- Board queue item: unchanged, keypoint-gap-agent queue/_held/Qx-n19-board.json
  (`MATCHER=lg RUNS="raco:ssc:100:same raco:n15_random:100:same" sbatch euler/run.sbatch`, 5.5 GPU-h [P], read by tools/n19_read.py per results/main/n19_ssc_random_prereg.md).
- Blockers: VPN down 17 Dec, Euler home 43.64 of 45 GB > 42 GB, Kinga's yes.
- Picker smoke only: no fail number and no verdict on the novelty claim.

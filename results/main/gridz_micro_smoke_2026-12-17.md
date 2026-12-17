# gridz MICRO smoke, 17 Dec 2026 (laptop, VPN down). MICRO smoke only, no verdict.

**Why gridz_dev1 is 0/12: queued and run, every trial crashed.** Promoted from _held 31 Oct, submitted (jobs 19074851, 19074854), both COMPLETED, 0 rows (agent ledger 31 Oct; results/DOCTOR_2026-10-31.md).
- Cause (inferred, Euler logs not read): kpbench/tune.py `optimize(..., catch=(Exception,))` turns a raising trial into a FAIL trial, so the job ends COMPLETED with n_complete 0 of n_total 12.
- What raised: same night, 2 DEV flights had lost raw frames ('cache has 577 frames, flight has 384', bench.py:175); every tune trial runs all 12 DEV flights.
- Fixed since: T27 18 Nov, DEV 12/12 runnable. The gridz code was on origin/main from 30 Oct (125b9cf2), so "gridz missing on Euler" is unlikely (check: `grep -c gridz ~/kpbench/kpbench/pickers.py`).
- It was not requeued afterwards (doctor: "requeue after restore"), so it stayed at 0/12.
- Hazard: enqueue_seeds() skips the 4 seeds if the study already has trials. The Euler journal gridz_dev1 holds 12 FAIL trials, so move it aside before resubmitting.

**Smoke** (393 MICRO frames, 2 flights, K 100, cache/*.npz candidates; tools/picker_smoke.py + a count script)

| picker | det | n frames | short (< 100 picks) | dup | non-finite | fill fail | ms/frame |
|---|---|---|---|---|---|---|---|
| gridz0.5m1 | raco / sp | 393 / 393 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.0 / 3.1 |
| gridzr0.5m1 | raco / sp | 393 / 393 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3.8 / 4.1 |
| gridz0.3m1 | raco / sp | 393 / 393 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2.8 / 3.0 |
| gridz0.15m0.5 (range edge) | raco / sp | 393 / 393 | 0 / 0 | 0 / 0 | 0 / 0 | - | - |
| gridzr1.5m5 (range edge) | raco / sp | 393 / 393 | 0 / 0 | 0 / 0 | 0 / 0 | - | - |

- No MICRO frame has fewer than 100 depth candidates, so "short" here only tests the picker itself, not small candidate sets.
- tools/gridz_smoke.py (synthetic planes) PASS: area_cv <= 0.0042 at tilt 0/30/60, zmin clamp finite.
- Dry-run of 9 trials (`python -m kpbench.tune --study gridz_dev1 --dry-run --trials 9`): gridz0.5m1 gridzr0.5m1 gridz0.3m1 gridzr0.3m1 gridzr0.601m1.75 gridzr0.411m3.9 gridz0.929m1.69 gridzr0.177m0.611 gridzr0.9m3.71.
- Not testable here: fail, rep5 and hull rows need flight images and poses (evaluate on dev_flat). These rows come from Euler only.

**Kill vs smoke:** kill = > 5 % of MICRO frames short. Result: 0/393 (0 %) for all 5 settings, both detectors. Kill not met; gridz_dev1 may be queued.

**Queue item** (field names copied from queue/Qt-gridz_dev1.json; tune items carry split/K in the study name: dev_flat, K 100 default, lg)
```json
{"id": "Qt-gridz_dev1-r2", "kind": "tune", "study": "gridz_dev1", "trials": 9, "goal": "MAIN", "autochain_gate": false,
 "one_line": "gridz family rerun after DEV restore (T27 18 Nov): pixel grid, cell side s*f/max(z,zmin), or plane-rectified (gridzr), K100, DEV 936 flat, lg; depth-grid control for SUB4",
 "expected_gpu_hours": 3.6, "status": "held", "round": 2,
 "kill_number": "0/9 trials at DEV fail_flat <= 12.98 (10 % under 14.42) -> no DEV gate, K100 picker tuning closed",
 "rep5_floor": "trial with flat < 12.98 but rep5 < 0.4519 (dpp0.5 DEV flat rep5, 936 frames) is reported as rep5-dominated, not gated",
 "moves": "MAIN DEV flat fail 14.42 % (936): gate need <= 12.98; control vs cube_dev1 13.66",
 "note": "engineer 2026-12-17 MICRO smoke PASS (0/393 short, 5 settings, raco+sp). Before submit: mv ~/kpbench/results/tune/gridz_dev1.journal aside (12 FAIL trials, else seeds skipped). tune.sh default 6 workers rounds 9 up to 12 trials: run 'bash euler/tune.sh gridz_dev1 9 3' (3 workers x 3). Night 1 beside cand14, per dispatch 17 Dec."}
```

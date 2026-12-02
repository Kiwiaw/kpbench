# Single post-FREEZE Euler job: frozen item list (MAIN T65 step 2b, dispatch 2026-12-02 13:10)

Nothing is submitted. The job starts only after Kinga's A/B answer, or under the default B-lite at 2026-12-03 12:00.
Spec and costs: results/main/postfreeze_job_spec_2026-12-01.md (estimates [P], not sacct times).

## Laptop end-to-end timing (step 2b): not possible here
- The laptop has the MICRO cached candidates only (cache/*_raco.npz); flight images and poses are gone, so detect, match and pose cannot be timed on the laptop.
- The select stage is timed and now audited: C45 PASS on all 4 cost points (results/audit/2026-12-02_timing_audit.md), two timers agree within the gap to the neighbouring point; planted 10 ms recovered (10.09 / 10.04 ms).
- Dispatch kill ("timing order of the 4 cost points not stable") not met: both timers give the same order 1 < 2 < 3 < 4 (A 0.990 / 1.100 / 3.79 / 24.01 ms, B 0.968 / 1.008 / 3.84 / 23.83 ms). Thin margin: point 2 (cube0.5 K400) |A - B| 0.092 ms vs gap 0.110 ms, so points 1 and 2 are quoted as near-tied, not as a speed claim.
- So the full detect + select + match + pose line stays item 1 of the job (0.3 GPU-h).

## Conditions decided today
| item | condition (dispatch 2 Dec 13:10) | result today | stays |
|---|---|---|---|
| 1 F4 timing | T69 timing audit PASS | C45 PASS 4/4 points | yes |
| 3 N15 layout control | T64 MICRO end to end PASS (wiring check: plant added after the statistic, see review in the note) | planted +0.050 back as +0.0506 [+0.0489, +0.0523], tol 0.005; random null +0.0001 (results/sub3/n15_micro_e2e_2026-12-02.md) | yes |
| 4 T59/T33 dump | T59 null calibrates (<= 5 % CIs exclude 0, mean in [-1.53, +1.53]) | 2 / 50 = 4.0 %, mean -0.16 pt (results/sub1/t59_null_calib_2026-12-02.md) | yes |
| 5 rep5 K400 re-derivation | CPU, no condition | - | yes |
| 2 random K100 control | prereg committed before submit | no prereg | out |
| 6, 7 | no prereg | - | out |

## Frozen list
**Items 1, 3, 4, 5 = 0.3 + 4.0 + 6.0 + 0 = 10.3 GPU-h [P] <= 12.** Cut order if the real cost overruns: item 4 first (6.0), as the dispatch says.
N16 (2.4 GPU-h, results/main/n16_n18_spec_2026-12-02.md) and N17 P1 (8.3 GPU-h, results/main/n17_depth_vs_pixel_prereg.md) are NOT in this job; they need a second budget after the A/B answer.

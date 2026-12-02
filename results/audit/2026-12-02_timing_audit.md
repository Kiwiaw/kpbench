# Timing harness audit, second method (C45, SUB2 ticket T69, 2 Dec 2026)

## Pre-registered rule (written before any C45 number)

Frames: MICRO cached raco candidates (splits.json micro: hospital/P041 153 + oldtown/P001 240 = 393 query frames), subsampled
exactly as `tools/f4_timing.py --dry` does (every len//60-th frame, first 60), so both methods time the same 60 frames.
Timing child: a fresh Python process with OMP / MKL / OPENBLAS / NUMEXPR / VECLIB threads = 1 set before numpy is imported;
the child reports threadpoolctl's view of the BLAS thread count.

- Method A = `tools/f4_timing.py` dry(): StageTimer (perf_counter_ns) around the picker call, repeat 0 dropped, estimator A
  (median over 3 kept repeats of the per-frame mean) = the "select A ms" column of `--dry`.
- Method B = independent harness in kpbench/audit.py: per frame `timeit.Timer(picker call).repeat(4, number=1)`, first repeat
  dropped as warm-up, per-frame time = median of the 3 kept; reported as median + IQR over frames; the value compared with A is
  the mean over frames (A is a mean). A process_time total per pass is printed as a third, report-only number.
- Cost points (results/main/f4_end_to_end_timing_prereg.md): 1 cube0.5 K100, 2 cube0.5 K400, 3 dpplazy0.5 K100, 4 dpplazy0.5 K400
  (dpp0.5 points are timed on the lazy path, as the prereg says).

FAIL (timing numbers frozen, post-FREEZE job item 1 held out) if any of:
1. a cost point where |A - B| > gap to its neighbouring cost point, neighbour = adjacent row of the prereg table (point 1: |p2 - p1|;
   points 2, 3: the smaller of the two adjacent gaps; point 4: |p4 - p3|), gaps taken from method A;
2. planted 10 ms (cube0.5 K100 wrapped with a 10 ms busy-wait inside the timed call) not recovered within +-1 ms by either method
   (planted minus unplanted, same frames);
3. timed spans differ: source check that select_time.py, t55_lazy.py and f4_timing.py each time only the picker call (one call
   expression inside the timer, candidate arrays built outside it) with one timed line shared by every rule, and that method B
   times the same span.
Reported, not gating: eager dpp0.5 vs lazy dpplazy0.5 on the same 60 frames (both methods, plus pick identity), thread info.

## Results (written by `python -m kpbench.audit --only C45`, 2026-12-02)

Verdict: **PASS**

Frames: 60 of 393 MICRO query frames (F4 dry subsample); A = 3 kept repeats after 1 warm-up, B = 3 kept timeit repeats after 1 warm-up per frame. Machine: Intel64 Family 6 Model 198 Stepping 2, GenuineIntel, 20 logical cores, numpy 2.4.2, Python 3.14.2. Threads: OMP_NUM_THREADS=1, MKL_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, NUMEXPR_NUM_THREADS=1, VECLIB_MAXIMUM_THREADS=1; threadpoolctl openblas 1. C45 runtime 107 s (dry run 81 s).

### Cost points

| point | A f4_timing select ms | B timeit mean ms | B median [IQR] ms | B process_time ms/call | abs(A - B) | gap to neighbour | result |
|---|---|---|---|---|---|---|---|
| 1 cube0.5 K100 | 0.990 | 0.968 | 0.953 [0.938, 0.997] | 1.042 | 0.022 | 0.110 | PASS |
| 2 cube0.5 K400 | 1.100 | 1.008 | 0.999 [0.979, 1.023] | 1.042 | 0.092 | 0.110 | PASS |
| 3 dpplazy0.5 K100 | 3.790 | 3.841 | 3.575 [2.752, 4.862] | 3.906 | 0.051 | 2.690 | PASS |
| 4 dpplazy0.5 K400 | 24.010 | 23.831 | 20.575 [10.876, 28.889] | 23.828 | 0.179 | 20.220 | PASS |

### Spans

select_time.py, t55_lazy.py, f4_timing.py dry: one picker call per timer, arrays outside, one timed line for every rule; method B times `fn(u, v, s, z, K)` in a timeit lambda with arrays built outside.

### Planted 10 ms (cube0.5 K100 + 10 ms busy-wait inside the call)

A: 0.963 -> 11.056 ms, recovered 10.093 ms; B: 1.000 -> 11.044 ms, recovered 10.045 ms; rule +-1 ms -> PASS

### Eager dpp0.5 vs lazy dpplazy0.5 (same 60 frames, report only)

A (f4 dry): K100 eager 19.44 vs lazy 3.79 ms (5.1x); K400 eager 267.60 vs lazy 24.01 ms (11.1x). B (timeit): K100 eager 22.27 vs lazy 3.84 ms (5.8x). Identical K100 picks on 60 / 60 frames.

Command: `python -m kpbench.audit --only C45` (child: `python -c "from kpbench.audit import c45_child; ..."` with the thread variables = 1).

## Review (2026-12-02, second reader)
- A is parsed from the --dry text at 2 decimals; worst case for point 2 is 0.097 vs gap 0.100, still PASS. The gap rule is loose for points 3 and 4 (tolerance 71 % / 84 % of the value), observed agreement 1.3 % / 0.7 %. The planted 10 ms shares the clock with both timers, so it checks units and wiring only.

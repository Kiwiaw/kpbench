"""T65 step 1b (MAIN, dispatch 2026-12-06 13:15): on the same 60 MICRO frames as tools/f4_micro_proxy.py
  (1) pick mismatch dpplazy0.5 vs dpp0.5 (the board row) at K100 and K400: same index sets, same order
  (2) why estimators A (mean over frames) and B (20 % trimmed mean) disagree on the pose stage: per-frame pose time vs
      correspondences, inliers and RANSAC outcome; share of the A - B gap carried by the slowest 10 % of frames.

  python tools/t65_step1b.py [--frames 60] [--repeats 5]

Toy: pose times 1, 1, 1, 1, 1, 1, 1, 1, 1, 40 ms -> mean (A-like) 4.9, 20 % trimmed mean (B) 1.0; the one 40 ms frame is
a RANSAC run that never reaches the confidence stop and does all 2000 iterations.
"""
import argparse, os, sys, time
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f4_micro_proxy import frames


def mismatch(fr):
    """-> {K: (frames with a different index set, frames with the same set but another order, frames)}"""
    from kpbench import pickers
    a, b = pickers.parse('dpp0.5'), pickers.parse('dpplazy0.5'); out = {}
    for K in (100, 400):
        nset = nord = 0
        for C, q, _ in fr:
            u, v, s, z, d = C.frame(q)
            i, j = np.asarray(a(u, v, s, z, K)), np.asarray(b(u, v, s, z, K))
            if set(i.tolist()) != set(j.tolist()):
                nset += 1
            elif not np.array_equal(i, j):
                nord += 1
        out[K] = (nset, nord, len(fr))
    return out


def pose_tail(fr, repeats):
    """per frame and point: median pose ms over repeats, n correspondences, n inliers (cube0.5 and dpplazy0.5 at K100/K400)"""
    from kpbench import pickers
    from kpbench.bench import match_lightglue, pnp
    from kpbench.data import to3d
    rows = []
    for name in ('cube0.5', 'dpplazy0.5'):
        fn = pickers.parse(name)
        for K in (100, 400):
            for C, q, kfs in fr:
                k = kfs[0]; u, v, s, z, d = C.frame(k); ik = np.asarray(fn(u, v, s, z, K))
                u, v, s, z, d = C.frame(q); i = np.asarray(fn(u, v, s, z, K))
                ku, kv, kz = C.frame(k)[0][ik], C.frame(k)[1][ik], C.frame(k)[3][ik]
                qi, mk = match_lightglue(np.stack([u[i], v[i]], 1), d[i], [(np.stack([ku, kv], 1), C.frame(k)[4][ik])])
                P = to3d(ku, kv, kz); obj = np.array([P[m[1]] for m in mk]).reshape(-1, 3)
                img = np.stack([u[i], v[i]], 1)[qi].reshape(-1, 2); ts = []
                for _ in range(repeats + 1):
                    t0 = time.perf_counter(); res = pnp(obj, img, np.eye(3), np.zeros(3)); ts.append(1e3 * (time.perf_counter() - t0))
                rows.append((name, K, len(obj), res[2], float(np.median(ts[1:]))))
    return rows


def trim20(x):
    x = np.sort(np.asarray(x)); k = int(0.2 * len(x))
    return float(x[k:len(x) - k].mean())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', type=int, default=60); ap.add_argument('--repeats', type=int, default=5)
    ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'main', 't65_step1b_2026-12-06.md')); a = ap.parse_args()
    fr = frames(a.frames); mm = mismatch(fr); rows = pose_tail(fr, a.repeats)
    L = ['# T65 step 1b: pick mismatch dpplazy0.5 vs dpp0.5, and the pose-stage tail (MAIN, 2026-12-06)', '',
         f'Script: tools/t65_step1b.py, same {len(fr)} MICRO frames as tools/f4_micro_proxy.py (5 Dec). Laptop only, no outcome read. [P] like the 5 Dec proxy.', '',
         '## (1) Pick mismatch (the 5 Dec proxy timed dpplazy0.5; the board row is dpp0.5, 192 of 1813 flat)', '',
         '| K | frames with a different pick set | same set, other order | frames |', '|---|---|---|---|']
    L += [f'| {K} | {n} | {o} | {f} |' for K, (n, o, f) in mm.items()]
    L += ['', '## (2) Pose stage per frame (pnp only, median of repeats, query vs nearest keyframe)', '',
          '| point | mean ms (A-like) | 20 % trimmed ms (B) | slowest 10 % frames: share of sum | median corr | median inl | frames inl < 6 | rho(ms, inl/corr) |',
          '|---|---|---|---|---|---|---|---|']
    for name in ('cube0.5', 'dpplazy0.5'):
        for K in (100, 400):
            r = [x for x in rows if x[0] == name and x[1] == K]; ms = np.array([x[4] for x in r]); nc = np.array([x[2] for x in r]); ni = np.array([x[3] for x in r])
            top = np.sort(ms)[::-1][:max(1, len(ms) // 10)]; ratio = np.where(nc > 0, ni / np.maximum(nc, 1), 0)
            rk = lambda x: np.argsort(np.argsort(x)); rho = float(np.corrcoef(rk(ms), rk(ratio))[0, 1])
            L.append(f'| {name} K{K} | {ms.mean():.2f} | {trim20(ms):.2f} | {top.sum() / ms.sum():.2f} | {int(np.median(nc))} | {int(np.median(ni))} | {int((ni < 6).sum())} | {rho:+.2f} |')
    L += ['']
    open(a.out, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()

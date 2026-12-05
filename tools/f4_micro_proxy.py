"""F4 laptop proxy (MAIN T65, dispatch 2026-12-05): select + match + pose time per query frame on MICRO cached candidates.

  python tools/f4_micro_proxy.py [--frames 60] [--repeats 3]

The laptop has cached candidates (u, v, s, z, desc) but no images and no poses, so this is NOT the registered F4 result:
  - detect is not timed (needs images; Euler step), reported as missing
  - match = bench.match_lightglue of the K query picks against the picks of every keyframe within +-WIN frames (same picker,
    picks precomputed: map building is per flight and excluded, as in the prereg)
  - pose = bench.pnp on the matches to the NEAREST keyframe only, 3D in that keyframe's camera frame (no world poses on the
    laptop); RANSAC sees real geometry, but fewer correspondences than the benchmark's world map -> pose time is a lower bound
Points interleaved per repeat (rule 3), repeat 0 dropped, estimators A and B from tools/f4_timing.py.
Toy: select 2 + match 40 + pose 8 = 50 ms vs select 4 + 40 + 8 = 52 ms -> 2x in selection is 1.04x here.
"""
import argparse, json, os, sys, platform
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f4_timing import StageTimer, summary, TOL

POINTS = (('cube0.5', 100), ('cube0.5', 400), ('dpplazy0.5', 100), ('dpplazy0.5', 400))


def frames(n_frames):
    """MICRO flat queries, evenly subsampled; -> list of (cache, query index, keyframe indices nearest first)"""
    from kpbench.data import KF, WIN
    from kpbench.cache import Cands
    micro = json.load(open(os.path.join(ROOT, 'splits.json')))['micro']; out = []
    for fid, qs in micro.items():
        C = Cands(fid.replace('/', '_'), 'raco')
        for q in qs:
            kfs = [k for k in range(0, C.N, KF) if k != q and abs(k - q) <= WIN]
            if kfs:
                out.append((C, q, sorted(kfs, key=lambda k: abs(k - q))))
    return out[::max(1, len(out) // n_frames)][:n_frames]


def run(n_frames, repeats):
    import torch
    from kpbench import pickers
    from kpbench.bench import match_lightglue, pnp
    from kpbench.data import to3d
    fr = frames(n_frames); fns = {n: pickers.parse(n) for n, _ in POINTS}
    # map: keyframe picks per point, precomputed (per flight, not per frame)
    kmap = {}
    for name, K in POINTS:
        for C, q, kfs in fr:
            for k in kfs:
                key = (name, K, id(C), k)
                if key not in kmap:
                    u, v, s, z, d = C.frame(k); i = np.asarray(fns[name](u, v, s, z, K))
                    kmap[key] = (np.stack([u[i], v[i]], 1), d[i], to3d(u[i], v[i], z[i]))
    timers = {p: StageTimer() for p in POINTS}; I3, t0 = np.eye(3), np.zeros(3); ninl = {p: [] for p in POINTS}
    for r in range(repeats + 1):
        for p in POINTS:                                  # points interleaved within every repeat
            name, K = p; t = timers[p]
            for C, q, kfs in fr:
                u, v, s, z, d = C.frame(q)
                with t('select'):
                    i = np.asarray(fns[name](u, v, s, z, K))
                kf = [kmap[(name, K, id(C), k)] for k in kfs]
                with t('match'):
                    qi, mk = match_lightglue(np.stack([u[i], v[i]], 1), d[i], [(a, b) for a, b, _ in kf])
                    if torch.cuda.is_available():
                        torch.cuda.synchronize()
                sel = [j for j, (ki, _) in enumerate(mk) if ki == 0]
                obj = np.array([kf[0][2][mk[j][1]] for j in sel]).reshape(-1, 3); img = np.stack([u[i], v[i]], 1)[qi[sel]].reshape(-1, 2)
                with t('pose'):
                    res = pnp(obj, img, I3, t0)
                if r == 1:
                    ninl[p].append(res[2])
                t.next_frame()
            t.next_repeat()
    return fr, timers, ninl


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', type=int, default=60); ap.add_argument('--repeats', type=int, default=3)
    ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'main', 'f4_micro_proxy_2026-12-05.md')); a = ap.parse_args()
    import torch, cv2
    fr, timers, ninl = run(a.frames, a.repeats)
    S, rep = {}, {}
    for p, t in timers.items():
        T = t.table(); S[p] = summary(T)
        e2e = T[:, :, 1:].sum(2).mean(1)                  # per kept repeat: mean over frames of select+match+pose
        rep[p] = (e2e, T.shape[0], T.shape[1])
    L = ['# F4 laptop proxy: select + match + pose per frame on MICRO (MAIN T65, 2026-12-05)', '',
         'Script: tools/f4_micro_proxy.py. Prereg: results/main/f4_end_to_end_timing_prereg.md. NOT the registered F4 result: MICRO '
         'frames (not the 3 FRESH-1 flights), no detect stage (no images on the laptop), pose on the nearest keyframe only (no poses on '
         'the laptop, so pose time is a lower bound). Label [P] until step 2 runs on Euler and SUB2 reads it.', '',
         'Machine: %s, %s, torch %s CUDA %s, OpenCV %s, cv2 threads %d.' % (platform.processor() or platform.machine(),
             torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu', torch.__version__, torch.version.cuda, cv2.__version__, cv2.getNumThreads()), '',
         '| point | frames | kept repeats | select A (B) ms | match A (B) ms | pose A (B) ms | select+match+pose A (B) ms | ratio to cube0.5 K100 A (B) | median inliers | estimators agree |',
         '|---|---|---|---|---|---|---|---|---|---|']
    base = S[POINTS[0]]
    for p in POINTS:
        s = S[p]; ta, tb = s['a'][1:].sum(), s['b'][1:].sum(); ba, bb = base['a'][1:].sum(), base['b'][1:].sum()
        agree = bool(np.all(np.abs(s['a'][1:] - s['b'][1:]) <= TOL * np.maximum(s['a'][1:], s['b'][1:])) and abs((ta / ba) / (tb / bb) - 1) <= TOL)
        L.append('| %s K%d | %d | %d | %.2f (%.2f) | %.2f (%.2f) | %.2f (%.2f) | %.2f (%.2f) | %.3fx (%.3fx) | %d | %s |' % (
            p[0], p[1], rep[p][2], rep[p][1], s['a'][1], s['b'][1], s['a'][2], s['b'][2], s['a'][3], s['b'][3], ta, tb, ta / ba, tb / bb,
            int(np.median(ninl[p])), 'yes' if agree else 'NO'))
    L += ['', '## Kill check (dispatch 2026-12-05): repeat-to-repeat spread vs the dpp0.5 - cube0.5 difference', '',
          '| K | cube0.5 per-repeat ms | dpplazy0.5 per-repeat ms | spread (max range of the two) | difference of medians | separable |', '|---|---|---|---|---|---|']
    sep_all = True
    for K in (100, 400):
        c, d = rep[('cube0.5', K)][0], rep[('dpplazy0.5', K)][0]
        spread = max(np.ptp(c), np.ptp(d)); diff = np.median(d) - np.median(c); sep = abs(diff) > spread; sep_all &= sep
        L.append('| %d | %s | %s | %.2f | %+.2f | %s |' % (K, ' / '.join('%.2f' % x for x in c), ' / '.join('%.2f' % x for x in d), spread, diff, 'yes' if sep else 'NO'))
    L += ['', 'Kill (spread > difference at any K -> "cost not separable on laptop", T65 moves to an Euler item): %s.' % ('not met' if sep_all else 'MET')]
    open(a.out, 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()

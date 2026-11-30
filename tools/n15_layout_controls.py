"""N15 layout controls for the K400 rep5 line (SUB3, dispatch 2026-11-29): two score-blind pickers + self-test + MICRO run.

  python tools/n15_layout_controls.py --selftest           # synthetic, no data
  python tools/n15_layout_controls.py --micro [--K 400]    # MICRO cached candidates, picker level (not evidence), writes results/sub3/n15_controls_smoke.md

Pre-registration: results/sub3/n15_layout_control_prereg.md. Arms (pool = candidates with depth, same K):
  n15_random   K candidates uniformly at random
  n15_rspread  0.5 m cubes (the cap's grid) served in random order, round robin, random member per cube
Both seeded by pickers.frame_seed, so a frame always gets the same picks. Toy: 4 cubes with 3 points each, K = 4 ->
n15_rspread takes one random point from each cube; n15_random may take 3 from one cube.
"""
import argparse, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT)
from kpbench import pickers
from kpbench.data import DEPTH_MAX

SIZE = 0.5


def n15_random(u, v, s, z, K):
    ok = np.flatnonzero(z < DEPTH_MAX); rng = np.random.default_rng(pickers.frame_seed(u, v))
    return rng.permutation(ok)[:K] if len(ok) else np.arange(min(K, len(u)))


def n15_rspread(u, v, s, z, K):
    ok = np.flatnonzero(z < DEPTH_MAX)
    if not len(ok):
        return np.arange(min(K, len(u)))
    rng = np.random.default_rng(pickers.frame_seed(u, v))
    key = np.floor(pickers.to3d(u[ok], v[ok], z[ok]) / SIZE).astype(int); g = {}
    for jj, j in enumerate(ok):
        g.setdefault(tuple(key[jj]), []).append(int(j))
    groups = [g[k] for k in sorted(g)]                                    # fixed start order, then shuffled (score-blind)
    groups = [[int(i) for i in rng.permutation(gr)] for gr in groups]
    groups = [groups[i] for i in rng.permutation(len(groups))]
    return pickers.round_robin(groups, K, keep_order=True)


def kappa(rep, rep0):
    """chance-corrected repeatability (prereg item 3): (rep - rep0) / (1 - rep0), rep0 = rep5 of n15_rspread on the same frames.
    Toy: rep 0.40, rep0 0.25 -> 0.15 / 0.75 = 0.20; rep = rep0 -> 0; rep 1 -> 1."""
    rep, rep0 = np.asarray(rep, float), np.asarray(rep0, float)
    return (rep - rep0) / (1 - rep0)


def kappa_selftest():
    """planted values: per-flight rep5 built from a chosen kappa must give it back; edge cases 0 and 1"""
    rng = np.random.default_rng(1); r0 = rng.uniform(0.1, 0.5, 13); k = rng.uniform(-0.1, 0.3, 13); rep = r0 + k * (1 - r0)
    return bool(np.allclose(kappa(rep, r0), k) and np.allclose(kappa(r0, r0), 0) and np.allclose(kappa(np.ones(13), r0), 1)
                and abs(float(kappa(0.40, 0.25)) - 0.20) < 1e-12)


def parse_check(cache, Ks=(100, 400)):
    """pickers.parse('n15_random' / 'n15_rspread') must give the same picks as the functions above on every MICRO cached frame"""
    import json
    micro = json.load(open(os.path.join(ROOT, 'splits.json')))['micro']; P = (('n15_random', n15_random), ('n15_rspread', n15_rspread))
    frames, diff = 0, {(n, K): 0 for n, _ in P for K in Ks}
    for fid, fr in micro.items():
        c = np.load(os.path.join(cache, '%s_raco.npz' % fid.replace('/', '_')))
        for f in fr:
            n = int(c['n'][f]); u, v, s, z = (c[k][f, :n].astype(float) for k in 'uvsz'); frames += 1
            for name, fn in P:
                for K in Ks:
                    diff[(name, K)] += not np.array_equal(np.asarray(pickers.parse(name)(u, v, s, z, K)), np.asarray(fn(u, v, s, z, K)))
    return frames, diff


def mean_nn(u, v):
    d = (u[:, None] - u[None]) ** 2 + (v[:, None] - v[None]) ** 2; d[np.diag_indices(len(u))] = np.inf
    return float(np.sqrt(d.min(1)).mean())


def selftest(n_frames=50, n=2000):
    """uniform keypoints on a fronto-parallel plane at 5 m: n15_rspread must spread more (mean nearest-neighbour distance in px)"""
    rng = np.random.default_rng(0); L = []; ok = True
    for K in (100, 400):
        nn = {'n15_random': [], 'n15_rspread': []}; fill = 0
        for _ in range(n_frames):
            u, v = rng.uniform(0, 640, n), rng.uniform(0, 480, n); s = np.sort(rng.uniform(0, 1, n))[::-1]; z = np.full(n, 5.0)
            z[rng.choice(n, 20, replace=False)] = DEPTH_MAX + 1                      # 20 candidates without depth must never be picked
            for name, fn in (('n15_random', n15_random), ('n15_rspread', n15_rspread)):
                i = np.asarray(fn(u, v, s, z, K)); fill += not (len(i) == K and len(set(i.tolist())) == K and (z[i] < DEPTH_MAX).all())
                assert (i == np.asarray(fn(u, v, s, z, K))).all()                      # same frame -> same picks
                nn[name].append(mean_nn(u[i], v[i]))
        a, b = np.array(nn['n15_random']), np.array(nn['n15_rspread']); good = fill == 0 and b.mean() > a.mean() and (b > a).sum() >= 35      # 35 of 50: one-sided sign p 0.0033
        ok = ok and good
        L.append('| %d | %d | %.2f | %.2f | %d / %d | %d | %s |' % (K, n_frames, a.mean(), b.mean(), int((b > a).sum()), n_frames, fill, 'PASS' if good else 'FAIL'))
    return ok, L


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--selftest', action='store_true'); ap.add_argument('--micro', action='store_true')
    ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'sub3', 'n15_controls_smoke.md'))
    ap.add_argument('--parsecheck', action='store_true', help='parse path = this tool on MICRO cache + kappa self-test (T64, 30 Nov)')
    ap.add_argument('--cache', default=os.path.join(ROOT, 'cache')); a = ap.parse_args()
    if a.parsecheck:
        frames, diff = parse_check(a.cache); kok = kappa_selftest(); ok = kok and not any(diff.values())
        print('kappa self-test %s; parse vs tool on %d MICRO frames: %s -> %s' % ('PASS' if kok else 'FAIL', frames,
              ', '.join('%s K%d %d differ' % (n, K, d) for (n, K), d in diff.items()), 'PASS' if ok else 'FAIL'))
        sys.exit(0 if ok else 1)
    ok, T = selftest()
    L = ['# N15 control pickers: self-test and MICRO execution proof (SUB3, 2026-11-29)', '',
         'Script: tools/n15_layout_controls.py. Prereg: results/sub3/n15_layout_control_prereg.md. MICRO numbers below are NOT evidence (execution proof only).', '',
         '## Synthetic self-test (2000 uniform keypoints on a plane at 5 m, 640 x 480 px, 20 without depth)', '',
         '| K | frames | mean NN px random | mean NN px random-spread | frames random-spread larger | fill fails | verdict |', '|---|---|---|---|---|---|---|'] + T
    L += ['', 'Self-test: %s (rule: K distinct picks with depth on every frame, same picks on a repeat call, mean NN distance larger for random-spread, and larger in >= 35 of 50 frames = sign p 0.0033).' % ('PASS' if ok else 'FAIL -> controls not trusted, N15 stays open')]
    print('\n'.join(L[5:]))
    if a.micro and ok:
        import json, time
        micro = json.load(open(os.path.join(ROOT, 'splits.json')))['micro']
        arms = (('n15_random', n15_random), ('n15_rspread', n15_rspread), ('cube0.5', pickers.parse('cube0.5')), ('dpp0.5', pickers.parse('dpp0.5')))
        L += ['', '## MICRO cached candidates, picker level (execution proof, not evidence)', '',
              'The laptop MICRO flight folder (local_data) is gone, so kpbench.evaluate cannot run here and no rep5 or pose value exists for the controls.'
              ' Run on cache/<flight>_raco.npz instead (as tools/picker_smoke.py): fill check and pixel layout only.', '',
              '| K | arm | frames | fill fails | mean NN px | ms / frame |', '|---|---|---|---|---|---|']
        for K in (100, 400):
            R = {n: [0, [], 0.0] for n, _ in arms}; frames = 0
            for fid, fr in micro.items():
                c = np.load(os.path.join(ROOT, 'cache', '%s_raco.npz' % fid.replace('/', '_')))
                for f in fr:
                    n = int(c['n'][f]); u, v, s, z = (c[k][f, :n].astype(float) for k in 'uvsz'); want = min(K, int((z < DEPTH_MAX).sum())); frames += 1
                    for name, fn in arms:
                        t = time.perf_counter(); i = np.asarray(fn(u, v, s, z, K)); R[name][2] += 1e3 * (time.perf_counter() - t)
                        R[name][0] += not (len(i) == want and len(set(i.tolist())) == len(i) and (z[i] < DEPTH_MAX).all()); R[name][1].append(mean_nn(u[i], v[i]))
            for name, _ in arms:
                L.append('| %d | %s | %d | %d | %.2f | %.1f |' % (K, name, frames, R[name][0], np.mean(R[name][1]), R[name][2] / frames)); print(L[-1])
                ok = ok and R[name][0] == 0
        L += ['', 'Both controls return K distinct picks with depth on every MICRO frame -> they can be registered as picker names for the FRESH-1 run (Euler). Open: an end-to-end evaluate run of the two controls has not been done anywhere yet.',
              'Seen, not evidence: on real frames the 0.5 m cubes spread picks in metres, not pixels; the pixel NN distance of random-spread is not above random here (the self-test plane is the one geometry where the two agree). The prereg sign caveat (G_layout may be negative) covers this.']
    if a.micro or a.selftest:
        open(a.out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()

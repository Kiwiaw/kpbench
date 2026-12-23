"""T75 SSC implementation check (23 Dec 2026): pick_ssc against the square-covering description, on 20 MICRO frames at K100.
  python tools/t75_ssc_check.py          -> markdown table + PASS / FAIL (exit 1 on FAIL); CPU only, no matching, no pose
Per frame: returned count / distinct / depth; the search replayed step by step (same rule as pick_ssc) must return the same picks;
kept set at the final square side w recounted by an O(n^2) loop (second code); kept count at w + 0.5 px; convex-hull share of the
image and rep5 (bench.repeat) next to grid."""
import os, sys, json
import numpy as np
from scipy.spatial import ConvexHull
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import Flight, DEPTH_MAX, W, H
from kpbench.cache import Cands, REPO
from kpbench.pickers import parse
from kpbench.bench import repeat

K, M, NPER = 100, 2000, 10


def brute_keep(u, v, w):
    """greedy square covering, strongest first, plain double loop: i is kept unless a kept j has |du| < w/2 and |dv| < w/2"""
    kept = []
    for i in range(len(u)):
        if not any(abs(u[i] - u[j]) < w / 2 and abs(v[i] - v[j]) < w / 2 for j in kept):
            kept.append(i)
    return np.array(kept, int)


def replay(u, v, T):
    """the binary search of pick_ssc with the brute-force covering: -> (final w, kept at w, steps, kept count at every step)"""
    lo, hi, best, trace = 1.0, float(max(W, H)), np.arange(len(u)), []
    for step in range(14):
        w = 0.5 * (lo + hi); kp = brute_keep(u, v, w); trace.append((round(w, 2), len(kp)))
        if len(kp) >= T:
            lo, best = w, kp
        else:
            hi = w
        if hi - lo < 0.5:
            break
    return lo, best, step + 1, trace


def hull_share(u, v):
    return float(ConvexHull(np.stack([u, v], 1)).volume / (W * H)) if len(u) >= 3 else 0.0


if __name__ == '__main__':
    micro = json.load(open(os.path.join(REPO, 'splits.json')))['micro']
    ssc, grid = parse('ssc'), parse('grid'); rows, bad = [], []
    print('| flight | frame | cand. with depth | ssc returned / distinct / with depth | steps | final w px | kept at w | kept at w+0.5 | min kept >= K step | brute = picker | hull ssc | hull grid | rep5 ssc | rep5 grid |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for fid, qs in micro.items():
        F = Flight(fid); C = Cands(F.slug, 'raco'); trees = {}
        for q in [qs[i] for i in np.linspace(0, len(qs) - 1, NPER).round().astype(int)]:
            u, v, s, z, _ = C.frame(q); ok = np.flatnonzero(z < DEPTH_MAX)[:M]
            assert np.all(np.diff(s) <= 1e-9), 'candidates not in score order'
            i = np.asarray(ssc(u, v, s, z, K), int); g = np.asarray(grid(u, v, s, z, K), int)
            w, kept, steps, trace = replay(u[ok], v[ok], min(len(ok), K)); mine = ok[kept[:K]]
            above = len(brute_keep(u[ok], v[ok], w + 0.5))
            same = len(mine) == len(i) and bool(np.all(mine == i))
            strongest = bool(np.all(np.diff(i) > 0))                      # returned in score order = K strongest of the kept set
            okrow = (len(i) == K and len(set(i.tolist())) == K and bool(np.all(z[i] < DEPTH_MAX)) and len(kept) >= K and same and strongest)
            if not okrow:
                bad.append((fid, q))
            r_s, r_g = repeat(F, C, q, i, trees)[1], repeat(F, C, q, g, trees)[1]
            rows.append(dict(flight=fid, q=int(q), n_depth=int(len(ok)), returned=int(len(i)), distinct=len(set(i.tolist())), steps=steps, w=round(w, 2),
                             kept=int(len(kept)), kept_above=int(above), same=same, hull_ssc=round(hull_share(u[i], v[i]), 4),
                             hull_grid=round(hull_share(u[g], v[g]), 4), rep5_ssc=r_s, rep5_grid=r_g,
                             border_min_px=round(float(min(u[i].min(), v[i].min(), W - 1 - u[i].max(), H - 1 - v[i].max())), 1),
                             mean_rank=round(float(i.mean()), 1), mean_rank_grid=round(float(g.mean()), 1)))
            x = rows[-1]
            print('| %s | %d | %d | %d / %d / %d | %d | %.2f | %d | %d | %s | %s | %.3f | %.3f | %s | %s |' % (
                fid, q, x['n_depth'], x['returned'], x['distinct'], int((z[i] < DEPTH_MAX).sum()), steps, w, x['kept'], above,
                'yes' if all(n >= K for ww, n in trace if ww <= w) else 'no', 'yes' if same else 'NO', x['hull_ssc'], x['hull_grid'], r_s, r_g))
    m = lambda k: float(np.mean([r[k] for r in rows if r[k] is not None]))
    print('\nframes %d | returned = K on %d | kept >= K on %d | kept at w+0.5 < K on %d | brute = picker on %d' % (
        len(rows), sum(r['returned'] == K and r['distinct'] == K for r in rows), sum(r['kept'] >= K for r in rows),
        sum(r['kept_above'] < K for r in rows), sum(r['same'] for r in rows)))
    print('kept at final w: min %d, median %d, max %d | steps min %d max %d | closest pick to the border: %.1f px' % (
        min(r['kept'] for r in rows), int(np.median([r['kept'] for r in rows])), max(r['kept'] for r in rows),
        min(r['steps'] for r in rows), max(r['steps'] for r in rows), min(r['border_min_px'] for r in rows)))
    print('mean hull share ssc %.3f grid %.3f | mean rep5 ssc %.4f grid %.4f | mean candidate rank ssc %.0f grid %.0f' % (
        m('hull_ssc'), m('hull_grid'), m('rep5_ssc'), m('rep5_grid'), m('mean_rank'), m('mean_rank_grid')))
    json.dump(rows, open(os.path.join(REPO, 'results', 'main', 't75_ssc_check_2026-12-23.json'), 'w'), indent=1)
    print('CHECK %s' % ('PASS' if not bad else 'FAIL %s' % bad))
    sys.exit(1 if bad else 0)

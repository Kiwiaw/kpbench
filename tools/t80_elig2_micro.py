"""T80 MICRO screen of 24 Dec 2026 (post hoc): equal-eligibility comparator, fill arm, clustered holes.
  python tools/t80_elig2_micro.py [pix] [fill] [clus] [grid]   (default: all four, in this order; rows saved to results/eval/micro)

pix   `el0.3s<k>+dpp2d120a1`: pixel DPP over the same 70 % of candidates as the 23 Dec arm (same draw as tools/t80_elig_micro.py).
fill  `fl0.3s<k>+nz0.05s<k>+dpp0.5`: nobody is hidden; a hidden candidate gets the depth of the nearest candidate in the image that
      kept its depth, then 5 % noise on all depths, then dpp0.5.
clus  `cl0.3s1+nz0.05s1+dpp0.5` and `cl0.3s1+sd`: 8 x 6 image blocks taken in random order, every candidate with depth in a taken block
      is hidden, until >= 30 % of the candidates with depth are hidden.
grid  `el0.3s<k>+grid`: grid on the same 70 %.
Only the picker sees the mask, the noise and the filled depth: map points and scoring use the true depth.
Toy (fill): candidates at pixels 10, 20, 90 with depth 2, hidden, 8 m -> the hidden one reads 2 m (pixel 10 is nearer than 90)."""
import os, sys, json, zlib
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import DEPTH_MAX, W, H
from kpbench.pickers import parse
from kpbench.evaluate import evaluate

DROP, NX, NY = 0.3, 8, 6


def mask(mode, seed, u, v, z, F, q):
    """-> bool per candidate: depth hidden. el / fl = the 23 Dec random draw; cl = whole image blocks"""
    key = zlib.crc32(('%s/%d' % (F.id, q)).encode()); has = z < DEPTH_MAX
    if mode in ('el', 'fl'):
        return (np.random.default_rng([1000 + seed, key]).random(len(z)) < DROP) & has
    b = np.minimum((u // (W / NX)).astype(int), NX - 1) + NX * np.minimum((v // (H / NY)).astype(int), NY - 1)
    hide = np.zeros(len(z), bool)
    for blk in np.random.default_rng([2000 + seed, key]).permutation(NX * NY):
        if hide.sum() >= DROP * has.sum():
            break
        hide |= (b == blk) & has
    return hide


def pick_m(mode, seed, inner):
    """mask wrapper around `inner`; counts frames, eligible candidates, hidden share, picks on hidden candidates, pick rank"""
    def f(u, v, s, z, K, ctx=None, de=None):
        F, _, q = ctx; hide = mask(mode, seed, u, v, z, F, q); keep = (z < DEPTH_MAX) & ~hide
        if mode == 'fl':
            z2 = z.copy()
            if hide.any() and keep.any():
                j = cKDTree(np.stack([u[keep], v[keep]], 1)).query(np.stack([u[hide], v[hide]], 1))[1]
                z2[hide] = z[keep][j]
        else:
            z2 = np.where(hide, DEPTH_MAX, z)
        kw = {'ctx': ctx} if (getattr(inner, 'needs_ctx', False) or getattr(inner, 'needs_past', False)) else {}
        idx = np.asarray(inner(u, v, s, z2, K, **kw), int)
        f.n += 1; f.elig += int(keep.sum()); f.short += int(keep.sum() < K); f.leak += int(hide[idx].sum())
        f.share.append(float(hide.sum() / max(1, (z < DEPTH_MAX).sum()))); f.rank += float(idx.mean())
        return idx
    f.needs_past = True; f.n = f.elig = f.short = f.leak = 0; f.rank = 0.0; f.share = []
    return f


def run(name, pk):
    out, _, _ = evaluate(pk, 'micro', 100, 'raco', 'lg', save=True, name=name)
    out['fails_flat'] = int(round(out['fail_flat'] * out['n_flat'] / 100))
    out.update(frames=pk.n, mean_eligible=round(pk.elig / pk.n, 1), frames_lt_K=pk.short, hidden_picks=pk.leak,
               mean_rank=round(pk.rank / pk.n, 1), hidden_share=[round(float(x), 4) for x in (np.mean(pk.share), np.min(pk.share), np.max(pk.share))])
    print(json.dumps(out), flush=True)
    return out


if __name__ == '__main__':
    todo = sys.argv[1:] or ['pix', 'fill', 'clus', 'grid']; res = []
    fn = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'results', 'sub3', 't80_eligibility_micro_2026-12-24.json')
    for part in todo:
        if part == 'pix':
            arms = [('el0.3s%d+dpp2d120a1' % k, pick_m('el', k, parse('dpp2d120a1'))) for k in (1, 2, 3)]
        elif part == 'fill':
            arms = [('fl0.3s%d+nz0.05s%d+dpp0.5' % (k, k), pick_m('fl', k, parse('nz0.05s%d+dpp0.5' % k))) for k in (1, 2, 3)]
        elif part == 'clus':
            arms = [('cl0.3s1+nz0.05s1+dpp0.5', pick_m('cl', 1, parse('nz0.05s1+dpp0.5'))), ('cl0.3s1+sd', pick_m('cl', 1, parse('sd')))]
        elif part == 'grid':
            arms = [('el0.3s%d+grid' % k, pick_m('el', k, parse('grid'))) for k in (1, 2, 3)]
        elif part == 'ref':                              # reproduces a 23 Dec row (el0.3s1+sd, 152): wrapper check, not saved over
            arms = [('chk_el0.3s1+sd', pick_m('el', 1, parse('sd')))]
        for name, pk in arms:
            res.append(run(name, pk)); json.dump(res, open(fn, 'w'), indent=1)

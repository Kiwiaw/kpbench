"""T100 step 3: dpp0.5 with a score-power quality (results/sub3/score_power_prereg_2026-12-28.md).

  dppsp<sigma>g<g>   quality q = (s / max s)^g for candidates with depth and ranker score s > 0 (max over the frame);
                     s <= 0 -> never chosen by the DPP, used only as fill in score order when the DPP ran out of positives.
                     Toy: s = 800, max s = 1600, g = 1.836 -> q = 0.5^1.836 = 0.28.
  dppsp<sigma>c      control C: the rank-form quality exp(-rank / 100) of dpp<sigma> on the same positive-only pool.
A frame with max s <= 0 uses plain dpp<sigma> (rank form) and is counted in STATS['rankform'].

True scores come from a side file <CACHE_DIR>/<slug>_raco_scores.npz (tools/t100_scores.py: s (N, C) float32, ok (N,) bool);
the candidate cache itself stores rank only on the laptop and is not touched. A frame without stored scores raises.
Needs ctx = (Flight, Cands, frame) for the flight and frame index only (marked needs_past: no pose, no other frame)."""
import os
import numpy as np
from .data import to3d, DEPTH_MAX
from .cache import CACHE_DIR
from .pickers import dpp_greedy, fill

FLOOR = 1e-6
STATS = dict(frames=0, rankform=0, at_floor=0, npos=[])
_S = {}


def scores(F, f, m):
    """true ranker scores of the first m cached candidates of frame f"""
    if F.slug not in _S:
        p = os.path.join(CACHE_DIR, F.slug + '_raco_scores.npz')
        if not os.path.isfile(p):
            raise FileNotFoundError('no score side file %s (run tools/t100_scores.py)' % p)
        _S[F.slug] = np.load(p)
    d = _S[F.slug]
    if not d['ok'][f]:
        raise RuntimeError('%s frame %d: stored scores do not match the cached candidates' % (F.slug, f))
    return d['s'][f, :m].astype(np.float64)


def pick_dppsp(sigma, g=None):
    def f(u, v, s, z, K, ctx=None):
        F, _, fr = ctx; ok = np.flatnonzero(z < DEPTH_MAX)
        if not len(ok):
            return np.arange(min(K, len(u)))
        st = scores(F, fr, len(u)); so = st[ok]; STATS['frames'] += 1; pos = so > 0; STATS['npos'].append(int(pos.sum()))
        if so.max() <= 0:                                   # no positive score: rank form on all candidates with depth, counted
            STATS['rankform'] += 1
            q = np.exp(-np.arange(len(ok)) / 100.0); return fill(ok[dpp_greedy(to3d(u[ok], v[ok], z[ok]), q, K, sigma)], len(u), K, ok)
        pp = ok[pos]
        if g is None:
            q = np.exp(-np.flatnonzero(pos) / 100.0)        # control: rank among the candidates with depth, positive pool only
        else:
            q = (so[pos] / so.max()) ** g; STATS['at_floor'] += int((q <= FLOOR).sum())
        sel = pp[dpp_greedy(to3d(u[pp], v[pp], z[pp]), q, K, sigma)]
        return fill(sel, len(u), K, np.concatenate([pp, ok[~pos]]))      # fill: left-over positives first, then s <= 0, score order
    f.needs_past = True
    return f

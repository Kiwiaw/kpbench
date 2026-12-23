"""T80 MICRO screen of 23 Dec 2026: depth-eligibility arm and its no-spread control, then structured r 0.20 and r 0.10 seeds.
  python tools/t80_elig_micro.py [elig] [r20] [r10]      (default: all three, in this order; rows saved to results/eval/micro)

Eligibility arm `el0.3s<k>+nz0.05s<k>+dpp0.5`: per (flight, frame) a random 30 % of the candidates with depth are hidden from the
picker (their depth reads as missing), the rest carry 5 % independent depth noise; dpp0.5 spreads over the remaining 70 % only.
Control `el0.3s<k>+sd`: the first K by score among the SAME remaining candidates, no spread (the sd-style control that the
MegaDepth MVS-depth run lacks). Only the picker sees the mask and the noise: map points and scoring use the true depth.
Toy: 10 candidates with depth, seed draws {3, 7, 9} as hidden -> both pickers choose among the other 7; sd takes the K strongest."""
import os, sys, json, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import DEPTH_MAX
from kpbench.pickers import parse
from kpbench.evaluate import evaluate

DROP = 0.3


def pick_el(seed, inner, drop=DROP):
    """hide a random share `drop` of the candidates with depth (seed [1000 + seed, crc32('<flight>/<frame>')]), then inner"""
    def f(u, v, s, z, K, ctx=None, de=None):
        F, _, q = ctx
        rng = np.random.default_rng([1000 + seed, zlib.crc32(('%s/%d' % (F.id, q)).encode())])
        hide = (rng.random(len(z)) < drop) & (z < DEPTH_MAX)
        z2 = np.where(hide, DEPTH_MAX, z); f.n += 1; f.elig += int((z2 < DEPTH_MAX).sum()); f.short += int((z2 < DEPTH_MAX).sum() < K)
        kw = {'ctx': ctx} if (getattr(inner, 'needs_ctx', False) or getattr(inner, 'needs_past', False)) else {}
        idx = np.asarray(inner(u, v, s, z2, K, **kw), int)
        f.leak += int(hide[idx].sum())                 # picks on hidden candidates (only possible when fewer than K are eligible)
        return idx
    f.needs_past = True; f.n = f.elig = f.short = f.leak = 0
    return f


def run(name, pk):
    out, _, _ = evaluate(pk, 'micro', 100, 'raco', 'lg', save=True, name=name)
    extra = dict(frames=pk.n, mean_eligible=round(pk.elig / pk.n, 1), frames_lt_K=pk.short, hidden_picks=pk.leak) if hasattr(pk, 'leak') else {}
    out['fails_flat'] = int(round(out['fail_flat'] * out['n_flat'] / 100)); out.update(extra)
    print(json.dumps(out), flush=True)
    return out


if __name__ == '__main__':
    todo = sys.argv[1:] or ['elig', 'r20', 'r10']; res = []
    if 'elig' in todo:
        for k in (1, 2, 3):
            res.append(run('el0.3s%d+nz0.05s%d+dpp0.5' % (k, k), pick_el(k, parse('nz0.05s%d+dpp0.5' % k))))
            res.append(run('el0.3s%d+sd' % k, pick_el(k, parse('sd'))))
    if 'r20' in todo:
        for n in ('nz0.2f+dpp0.5', 'nz0.2b+dpp0.5'):
            res.append(run(n, parse(n)))
    if 'r10' in todo:
        for k in (1, 2, 3):
            res.append(run('nz0.1s%d+dpp0.5' % k, parse('nz0.1s%d+dpp0.5' % k)))
    json.dump(res, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'results', 'sub3', 't80_noise_micro_2026-12-23.json'), 'w'), indent=1)

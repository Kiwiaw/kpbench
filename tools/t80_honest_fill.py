"""T80 honest fill arms (results/sub3/t80_honest_fill_rule_2026-12-25.md), MICRO, K100, LightGlue, in the given map modes.
    python tools/t80_honest_fill.py [ret10 past4] [--ref]     (--ref: also pixel DPP dpp2d120a1; grid / dpp0.5 rows come from tools/past4_smoke.py)
hf: a pick on a filled candidate builds its map point from the filled depth; hd: it builds no map point.
Picker = the 24 Dec fill arm fl0.3s<k>+nz0.05s<k>+dpp0.5 (same hidden sets, k = 1, 2, 3). Rows saved to results/eval/micro."""
import os, sys, json
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench.data import DEPTH_MAX
from kpbench.cache import REPO
from kpbench.pickers import parse
from kpbench.evaluate import evaluate
from t80_elig2_micro import mask, pick_m


def map_depth(seed, drop):
    """depth of keyframe candidates as the MAP sees it: hidden candidates get the nearest kept candidate's depth (hf) or none (hd)"""
    def f(F, k, u, v, z):
        hide = mask('fl', seed, u, v, z, F, k); keep = (z < DEPTH_MAX) & ~hide; z2 = z.copy()
        if drop:
            z2[hide] = DEPTH_MAX
        elif hide.any() and keep.any():
            z2[hide] = z[keep][cKDTree(np.stack([u[keep], v[keep]], 1)).query(np.stack([u[hide], v[hide]], 1))[1]]
        return z2
    return f


if __name__ == '__main__':
    modes = [a for a in sys.argv[1:] if not a.startswith('--')] or ['ret10', 'past4']; res = []
    for m in modes:
        arms = [('dpp2d120a1', parse('dpp2d120a1'), None)] if '--ref' in sys.argv else []
        for arm, drop in (('hf', False), ('hd', True)):
            arms += [('%s0.3s%d+nz0.05s%d+dpp0.5' % (arm, k, k), pick_m('fl', k, parse('nz0.05s%d+dpp0.5' % k)), map_depth(k, drop)) for k in (1, 2, 3)]
        for name, pk, md in arms:
            o, _, _ = evaluate(pk if md else name, 'micro', 100, 'raco', 'lg', save=True, name=name, mapmode=m, map_depth=md)
            o['flat_fails'] = int(round(o['fail_flat'] * o['n_flat'] / 100))
            if md:
                o.update(picks_on_filled_per_frame=round(pk.leak / pk.n, 1), hidden_share=round(float(np.mean(pk.share)), 4))
            res.append(o); print(json.dumps(o), flush=True)
    fn = os.path.join(REPO, 'results', 'sub3', 't80_honest_fill_micro_2026-12-25.json')
    old = json.load(open(fn)) if os.path.exists(fn) else []
    json.dump(old + res, open(fn, 'w'), indent=1)

"""26 Dec MICRO arms in both map settings (results/main/kill_lines_2026-12-26.md): cube0.5 (MAIN), ssc (SUB4), dpp0.5 quality rescaling (SUB3).
    python tools/t99_micro_arms.py [arm ...]      (K100, LightGlue; rows saved to results/eval/micro; summary appended to results/main/micro_arms_2026-12-26.json)
dppsv0.5: dpp0.5 with quality = detector score value s_i / max s instead of exp(-rank / 100); same kernel (sigma 0.5 m), same fill.
Toy: scores 0.9, 0.6, 0.3 -> q 1.00, 0.67, 0.33 (rank form: 1.00, 0.99, 0.98)."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import to3d, DEPTH_MAX
from kpbench.cache import REPO
from kpbench.pickers import parse, fill, dpp_greedy
from kpbench.evaluate import evaluate


def pick_dppsv(sigma):
    def f(u, v, s, z, K):
        ok = np.flatnonzero(z < DEPTH_MAX)
        if not len(ok):
            return np.arange(min(K, len(u)))
        q = np.maximum(s[ok] / max(float(s[ok].max()), 1e-12), 1e-6)
        return fill(ok[dpp_greedy(to3d(u[ok], v[ok], z[ok]), q, K, sigma)], len(u), K, ok)
    return f


def ranked(pk):
    """wrap a picker to log the mean rank of its picks (candidates are stored strongest first)"""
    def f(u, v, s, z, K, **kw):
        i = pk(u, v, s, z, K, **kw); f.n += 1; f.rank += float(np.mean(i)) if len(i) else 0.0
        return i
    f.n = 0; f.rank = 0.0
    for a in ('needs_ctx', 'needs_past', 'needs_desc'):
        if getattr(pk, a, False): setattr(f, a, True)
    return f


ARMS = [('cube0.5', ('ret10', 'past4')), ('ssc', ('ret10', 'past4')), ('dpp0.5', ('ret10',)),
        ('dppsv0.5', ('ret10', 'past4')), ('dpp0.5a0.5', ('ret10', 'past4'))]

if __name__ == '__main__':
    want = sys.argv[1:]; fn = os.path.join(REPO, 'results', 'main', 'micro_arms_2026-12-26.json')
    for name, modes in ARMS:
        if want and name not in want:
            continue
        for m in modes:
            pk = ranked(pick_dppsv(0.5) if name == 'dppsv0.5' else parse(name))
            o, _, _ = evaluate(pk, 'micro', 100, 'raco', 'lg', save=(name != 'dpp0.5'), name=name, mapmode=m)   # dpp0.5 ret10 = reproduction only, the 25 Dec row stays
            o['flat_fails'] = int(round(o['fail_flat'] * o['n_flat'] / 100)); o['mean_pick_rank'] = round(pk.rank / pk.n, 1)
            print(json.dumps(o), flush=True)
            old = json.load(open(fn)) if os.path.exists(fn) else []
            json.dump(old + [o], open(fn, 'w'), indent=1)

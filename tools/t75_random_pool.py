"""T75 score-blind control (results/main/t75_random_pool_rule_2026-12-25.md): K random candidates of the 200 strongest, MICRO.
    python tools/t75_random_pool.py [ret10 past4]      (seeds 0-2, K100, LightGlue; rows saved to results/eval/micro)
Toy: frame with 200+ candidates -> 100 of ranks 0..199 without replacement, mean rank about 100; no depth filter, no spread."""
import os, sys, json, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.cache import REPO
from kpbench.evaluate import evaluate

POOL = 200


def pick_rnd(seed, pool=POOL):
    def f(u, v, s, z, K, ctx=None):
        F, _, q = ctx; n = min(pool, len(u))
        top = np.argsort(-s, kind='stable')[:n]                       # the n strongest (candidates are stored strongest first)
        idx = np.sort(np.random.default_rng([3000 + seed, zlib.crc32(('%s/%d' % (F.id, q)).encode())]).permutation(n)[:min(K, n)])
        f.n += 1; f.rank += float(idx.mean()) if len(idx) else 0.0
        return top[idx]
    f.needs_past = True; f.n = 0; f.rank = 0.0                        # needs_past only to receive the frame id for the seed; reads no other frame
    return f


if __name__ == '__main__':
    modes = sys.argv[1:] or ['ret10', 'past4']; res = []
    for m in modes:
        for k in (0, 1, 2):
            pk = pick_rnd(k)
            o, _, _ = evaluate(pk, 'micro', 100, 'raco', 'lg', save=True, name='rnd%ds%d' % (POOL, k), mapmode=m)
            o['flat_fails'] = int(round(o['fail_flat'] * o['n_flat'] / 100)); o['mean_pick_rank'] = round(pk.rank / pk.n, 1)
            res.append(o); print(json.dumps(o), flush=True)
    json.dump(res, open(os.path.join(REPO, 'results', 'main', 't75_random_pool_micro_2026-12-25.json'), 'w'), indent=1)

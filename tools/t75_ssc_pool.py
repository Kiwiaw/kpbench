"""T75 pool-matched SSC on MICRO (24 Dec 2026, screening).
  python tools/t75_ssc_pool.py rank        -> mean candidate rank of the picks of ssc1p<P> on the 20 frames of the 23 Dec check; picks P
  python tools/t75_ssc_pool.py run <P>     -> ssc1p<P> and ssc1p2000 on MICRO (laptop GPU): flat fails, rep5, hull share, mean rank

Rule for P (no pose result used): the P in {200, 300, 400, 600, 800} whose mean pick rank is closest to grid's on the same frames
(tie -> larger pool). Candidate rank = position in the score-ordered candidate list (0 = strongest).
Toy: grid picks ranks {0, 40, 215} -> mean 85; ssc1p400 mean 97, ssc1p300 mean 70 -> |97 - 85| = 12 < 15 -> P = 400."""
import os, sys, json
import numpy as np
from scipy.spatial import ConvexHull
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import Flight, W, H
from kpbench.cache import Cands, REPO
from kpbench.pickers import parse

K, POOLS = 100, (200, 300, 400, 600, 800)
OUT = os.path.join(REPO, 'results', 'main', 't75_ssc_pool_micro_2026-12-24.json')


def hull_share(u, v):
    return float(ConvexHull(np.stack([u, v], 1)).volume / (W * H)) if len(u) >= 3 else 0.0


def counted(inner):
    """wrapper: mean pick rank and hull share over every frame the evaluation picks on"""
    def f(u, v, s, z, K):
        idx = np.asarray(inner(u, v, s, z, K), int); f.n += 1; f.rank += float(idx.mean()); f.hull += hull_share(u[idx], v[idx])
        return idx
    f.n = 0; f.rank = f.hull = 0.0
    return f


if __name__ == '__main__':
    if sys.argv[1] == 'rank':
        frames = [(r['flight'], r['q']) for r in json.load(open(os.path.join(REPO, 'results', 'main', 't75_ssc_check_2026-12-23.json')))]
        names = ['grid'] + ['ssc1p%d' % p for p in POOLS] + ['ssc1p2000']; pk = {n: parse(n) for n in names}; rk = {n: [] for n in names}
        hl = {n: [] for n in names}; FC = {}
        for fid, q in frames:
            if fid not in FC:
                F = Flight(fid); FC[fid] = Cands(F.slug, 'raco')
            u, v, s, z, _ = FC[fid].frame(q)
            for n in names:
                i = np.asarray(pk[n](u, v, s, z, K), int); assert len(set(i.tolist())) == K, (n, fid, q, len(i))
                rk[n].append(float(i.mean())); hl[n].append(hull_share(u[i], v[i]))
        m = {n: round(float(np.mean(rk[n])), 1) for n in names}
        P = max(POOLS, key=lambda p: (-abs(m['ssc1p%d' % p] - m['grid']), p))
        res = dict(frames=len(frames), mean_rank=m, mean_hull={n: round(float(np.mean(hl[n])), 4) for n in names}, P=P)
        print(json.dumps(res)); json.dump(dict(rank=res), open(OUT, 'w'), indent=1)
    else:
        from kpbench.evaluate import evaluate
        res = json.load(open(OUT)); res['runs'] = []
        for n in ('ssc1p%d' % int(sys.argv[2]), 'ssc1p2000'):
            pk = counted(parse(n)); out, _, _ = evaluate(pk, 'micro', K, 'raco', 'lg', save=True, name=n)
            out['fails_flat'] = int(round(out['fail_flat'] * out['n_flat'] / 100))
            out.update(frames=pk.n, mean_rank=round(pk.rank / pk.n, 1), hull=round(pk.hull / pk.n, 4))
            print(json.dumps(out), flush=True); res['runs'].append(out)
        json.dump(res, open(OUT, 'w'), indent=1)

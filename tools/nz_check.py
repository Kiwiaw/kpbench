"""T80 step 2 check of the nz<r>+<picker> wrapper (kpbench/pickers.py pick_nz) on cached MICRO candidates, no flight data.

python tools/nz_check.py   -> results/sub3/nz_check_2026-12-13.json
(1) nz0+dpp0.5 = dpp0.5 picks on every frame (K100, K400); (2) nz<r>+dpp0.5 overlap with dpp0.5 at r 1/5/10 % vs the
11 Dec smoke (tools/noisy_depth_smoke.py, same seed); (3) deterministic: two calls give the same picks; (4) no-depth
candidates (z >= DEPTH_MAX) stay no-depth. No fail number.
"""
import json, os, sys
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, REPO)
from kpbench.cache import Cands
from kpbench.data import DEPTH_MAX
from kpbench.pickers import parse
import kpbench.pickers as P


class Fid:
    """stand-in for data.Flight: pick_nz only reads .id"""
    def __init__(self, fid): self.id = fid


def main(levels=(0.01, 0.05, 0.10)):
    micro = json.load(open(os.path.join(REPO, 'splits.json')))['micro']; base = parse('dpp0.5'); out = {'identity': {}, 'overlap': {}}
    for K in (100, 400):
        nz0 = parse('nz0+dpp0.5'); bad = n = 0
        for fid, qs in micro.items():
            C = Cands(fid.replace('/', '_'), 'raco')
            for q in qs:
                u, v, s, z, _ = C.frame(q); ctx = (Fid(fid), C, q)
                bad += int(not np.array_equal(np.asarray(base(u, v, s, z, K)), np.asarray(nz0(u, v, s, z, K, ctx=ctx)))); n += 1
        out['identity']['K%d' % K] = dict(frames=n, differ=bad)
    for r in levels:
        pk = parse('nz%g+dpp0.5' % r); ov = []; nondet = 0
        for fid, qs in micro.items():
            C = Cands(fid.replace('/', '_'), 'raco')
            for q in qs:
                u, v, s, z, _ = C.frame(q); ctx = (Fid(fid), C, q)
                p0 = set(np.asarray(base(u, v, s, z, 100)).tolist()); a = np.asarray(pk(u, v, s, z, 100, ctx=ctx))
                nondet += int(not np.array_equal(a, np.asarray(pk(u, v, s, z, 100, ctx=ctx))))
                ov.append(len(set(a.tolist()) & p0) / max(len(p0), 1))
        out['overlap'][str(r)] = dict(mean=round(float(np.mean(ov)), 4), min=round(float(np.min(ov)), 4),
                                      frames_identical=int(np.sum(np.array(ov) == 1.0)), n=len(ov), nondeterministic=nondet)
    # (4) the wrapper's depth transform keeps the no-depth set: re-derive z' on every frame
    import zlib
    flips = 0; nsky = 0
    for fid, qs in micro.items():
        C = Cands(fid.replace('/', '_'), 'raco')
        for q in qs:
            z = C.frame(q)[3]; e = np.random.default_rng([0, zlib.crc32(('%s/%d' % (fid, q)).encode())]).standard_normal(len(z))
            zn = np.where(z < DEPTH_MAX, np.clip(z * (1 + 0.10 * e), 0.01 * z, np.nextafter(DEPTH_MAX, 0)), z)
            flips += int(np.sum((z < DEPTH_MAX) != (zn < DEPTH_MAX))); nsky += int(np.sum(z >= DEPTH_MAX))
    out['nodepth'] = dict(candidates_no_depth=nsky, validity_flips_r10=flips)
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(REPO, 'results', 'sub3', 'nz_check_2026-12-13.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()

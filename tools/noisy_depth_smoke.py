"""SUB3 noisy-depth smoke (prereg results/sub3/noisy_depth_prereg_2026-12-11.md): does depth noise reach dpp0.5's picks?

python tools/noisy_depth_smoke.py   -> results/sub3/noisy_depth_smoke_2026-12-11.json
MICRO query frames from splits.json, cached candidates only (no flight data needed): pick overlap |P_r & P_0| / |P_0|
for z' = z (1 + r e), e ~ N(0, 1), per-frame seed from (flight, frame). No fail number.
"""
import json, os, sys, zlib
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, REPO)
from kpbench.cache import Cands
from kpbench.pickers import parse


def noisy(z, r, flight, f):
    """z (1 + r e), clipped at 0.01 z; e fixed per (flight, frame)."""
    rng = np.random.default_rng([0, zlib.crc32(('%s/%d' % (flight, f)).encode())])
    return np.maximum(z * (1 + r * rng.standard_normal(len(z))), 0.01 * z)


def main(K=100, levels=(0.0, 0.01, 0.05, 0.10)):
    micro = json.load(open(os.path.join(REPO, 'splits.json')))['micro']; pk = parse('dpp0.5'); out = {}
    for fid, qs in micro.items():
        C = Cands(fid.replace('/', '_'), 'raco'); ov = {r: [] for r in levels}
        for q in qs:
            u, v, s, z, _ = C.frame(q); p0 = set(np.asarray(pk(u, v, s, z, K)).tolist())
            for r in levels:
                pr = set(np.asarray(pk(u, v, s, noisy(z, r, fid, q), K)).tolist())
                ov[r].append(len(pr & p0) / max(len(p0), 1))
        out[fid] = {str(r): dict(mean=round(float(np.mean(o)), 4), min=round(float(np.min(o)), 4), frames_identical=int(np.sum(np.array(o) == 1.0)), n=len(o)) for r, o in ov.items()}
        print(fid, json.dumps(out[fid]))
    json.dump(out, open(os.path.join(REPO, 'results', 'sub3', 'noisy_depth_smoke_2026-12-11.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()

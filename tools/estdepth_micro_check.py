"""T80 item B pipeline check on MICRO (20 Dec 2026): does the predicted depth reach dpp0.5's picks, and how wrong is it?

  python tools/estdepth_micro_check.py [tag]     (maps from tools/estdepth_maps.py)
Per MICRO query frame, cached candidates: pick overlap |P_ed & P_0| / |P_0| (K100) and the relative depth error
|z' - z| / z of the median-aligned predicted depth over candidates with depth. No fail number (evaluate gives that).
"""
import json, os, sys
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, REPO)
from kpbench.cache import Cands
from kpbench.data import Flight, DEPTH_MAX
from kpbench.estdepth import load_map, aligned_depth
from kpbench.pickers import parse


def main(tag='da2s', K=100):
    micro = json.load(open(os.path.join(REPO, 'splits.json')))['micro']; pk = parse('dpp0.5'); out = {}
    for fid, qs in micro.items():
        F = Flight(fid); C = Cands(fid.replace('/', '_'), 'raco'); ov, err, ident = [], [], 0
        for q in qs:
            u, v, s, z, _ = C.frame(q); z2 = aligned_depth(u, v, z, load_map(F, tag, q))
            p0 = set(np.asarray(pk(u, v, s, z, K)).tolist()); p1 = set(np.asarray(pk(u, v, s, z2, K)).tolist())
            ov.append(len(p0 & p1) / max(len(p0), 1)); ident += p0 == p1
            ok = z < DEPTH_MAX; err.append(float(np.median(np.abs(z2[ok] - z[ok]) / z[ok])))
        out[fid] = dict(n=len(qs), overlap_mean=round(float(np.mean(ov)), 4), overlap_min=round(float(np.min(ov)), 4),
                        frames_identical=int(ident), rel_err_median=round(float(np.median(err)), 4), rel_err_p90=round(float(np.quantile(err, 0.9)), 4))
        print(fid, json.dumps(out[fid]))
    json.dump(out, open(os.path.join(REPO, 'results', 'sub3', 'estdepth_micro_check_2026-12-20.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(*sys.argv[1:])

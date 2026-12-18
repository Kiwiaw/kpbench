"""T80 step 5 (engineer 2026-12-18): smoke of the r 0.20 arm (prereg addendum 16 Dec) with the nz_check code path.

python tools/nz_check_r20.py   -> results/sub3/nz_check_r20_2026-12-18.json
Pick overlap with dpp0.5 at K100 on the 393 MICRO frames (r 0.10 re-run as reference) and depth validity flips at r 0.20.
"""
import json, os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nz_check import REPO, Cands, Fid, parse, DEPTH_MAX   # noqa: E402


def main(levels=(0.10, 0.20)):
    micro = json.load(open(os.path.join(REPO, 'splits.json')))['micro']; base = parse('dpp0.5'); out = {'overlap': {}, 'flips': {}}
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
        flips = 0
        for fid, qs in micro.items():
            C = Cands(fid.replace('/', '_'), 'raco')
            for q in qs:
                z = C.frame(q)[3]; e = np.random.default_rng([0, zlib.crc32(('%s/%d' % (fid, q)).encode())]).standard_normal(len(z))
                zn = np.where(z < DEPTH_MAX, np.clip(z * (1 + r * e), 0.01 * z, np.nextafter(DEPTH_MAX, 0)), z)
                flips += int(np.sum((z < DEPTH_MAX) != (zn < DEPTH_MAX)))
        out['flips'][str(r)] = flips
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(REPO, 'results', 'sub3', 'nz_check_r20_2026-12-18.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()

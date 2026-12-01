"""Dry-run parse of every picker string in the post-FREEZE job spec (MAIN T65 step 2a, 2026-12-01).

Each string goes through pickers.parse and is called on the MICRO cached candidates (393 frames) at each K it is used with.
A frame passes when the picker returns K distinct in-range indices (or all candidates when fewer than K exist).
No pose, no fail value: this only proves the job will not die on a name or a shape.
    python tools/postfreeze_parse.py
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from kpbench import pickers

# picker string -> K values it is used with in the spec (items 1-6)
SPEC = {'n15_random': (50, 100, 200, 400), 'grid': (50, 100, 200, 400), 'cube0.5': (50, 100, 200, 400),
        'dpp0.5': (50, 100, 200, 400), 'dpplazy0.5': (50, 100, 200, 400), 'n15_rspread0.5': (400,),
        'dpp2d120a1': (100,)}


def frames():
    """MICRO cached candidates as (u, v, s, z) per query frame"""
    micro = json.load(open(os.path.join(ROOT, 'splits.json')))['micro']; fr = []
    for fid, qs in micro.items():
        c = np.load(os.path.join(ROOT, 'cache', '%s_raco.npz' % fid.replace('/', '_')))
        for f in qs:
            n = int(c['n'][f]); fr.append(tuple(c[k][f, :n].astype(float) for k in 'uvsz'))
    return fr


def check(name, Ks, fr):
    """-> (status, frames ok per K) ; status 'ok', 'needs ctx' or the parse error"""
    try:
        fn = pickers.parse(name)
    except Exception as e:
        return 'parse error: %r' % e, {}
    if getattr(fn, 'needs_desc', False) or getattr(fn, 'needs_frame', False):
        return 'needs ctx (desc/frame), not callable on the cache', {}
    out = {}
    for K in Ks:
        good = 0
        for u, v, s, z in fr:
            p = np.asarray(fn(u, v, s, z, K)); want = min(K, len(u))
            good += int(len(p) == want and len(np.unique(p)) == want and p.min() >= 0 and p.max() < len(u))
        out[K] = good
    return 'ok', out


def main():
    fr = frames(); print('MICRO frames', len(fr))
    for name, Ks in SPEC.items():
        st, out = check(name, Ks, fr)
        print('%-16s %s %s' % (name, st, ' '.join('K%d %d/%d' % (K, g, len(fr)) for K, g in out.items())))


if __name__ == '__main__':
    main()

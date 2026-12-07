"""N19 smoke (SUB4, 7 Dec): ssc (default ssc = ssc1p2000, Bailo 2018 ANMS) and n15_random (score-blind uniform random with depth)
return K valid, distinct candidate indices on the 60 MICRO frames of tools/f4_micro_proxy.py at K100. No pose, no fail number.

  python tools/n19_smoke.py [--frames 60] [--K 100]
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from f4_micro_proxy import frames

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', type=int, default=60); ap.add_argument('--K', type=int, default=100); a = ap.parse_args()
    from kpbench import pickers
    fr = frames(a.frames); ok_all = True
    for name in ('ssc', 'n15_random', 'dpp0.5'):
        pk = pickers.parse(name); good = 0; det = 0; sizes = []
        for C, q, _ in fr:
            u, v, s, z, d = C.frame(q)
            i = np.asarray(pk(u, v, s, z, a.K), int); i2 = np.asarray(pk(u, v, s, z, a.K), int); sizes.append(len(i))
            good += len(i) == a.K and len(set(i.tolist())) == len(i) and (i >= 0).all() and (i < len(u)).all()
            det += np.array_equal(i, i2)
        print('%-10s K%d: K distinct valid picks %d/%d, deterministic %d/%d, picks per frame %d-%d' % (name, a.K, good, len(fr), det, len(fr), min(sizes), max(sizes)))
        ok_all &= good == det == len(fr)
    print('N19 smoke:', 'PASS' if ok_all else 'FAIL')

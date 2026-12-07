"""SUB2 second method for T65 step 1b pick identity (dispatch 2026-12-07T13:20 SUB2).

6 Dec method (tools/t65_step1b.py): index sets and index order of dpp0.5 vs dpplazy0.5.
This method: per frame, the sorted (u, v, depth) coordinates of the picks, compared as float arrays, plus a sha1 of the
sorted coordinate bytes; K100 and K400; same 60 MICRO frames (f4_micro_proxy.frames). Self-test: one planted pick
swapped for an unpicked candidate must be caught on every frame.

  python tools/t65_pick_identity2.py [--frames 60]
"""
import argparse, hashlib, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from f4_micro_proxy import frames


def coords(u, v, z, idx):
    P = np.stack([u[idx], v[idx], z[idx]], 1).astype(np.float64)
    return P[np.lexsort(P.T[::-1])]


def digest(P):
    return hashlib.sha1(np.ascontiguousarray(P).tobytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', type=int, default=60); a = ap.parse_args()
    from kpbench import pickers
    A, B = pickers.parse('dpp0.5'), pickers.parse('dpplazy0.5'); fr = frames(a.frames); out = {}
    for K in (100, 400):
        same = hsame = caught = 0; npick = []
        for C, q, _ in fr:
            u, v, s, z, d = C.frame(q)
            i, j = np.asarray(A(u, v, s, z, K), int), np.asarray(B(u, v, s, z, K), int)
            Pa, Pb = coords(u, v, z, i), coords(u, v, z, j); npick.append((len(i), len(j)))
            same += Pa.shape == Pb.shape and np.array_equal(Pa, Pb); hsame += digest(Pa) == digest(Pb)
            rest = np.setdiff1d(np.arange(len(u)), j)          # planted: one pick replaced by an unpicked candidate
            if len(rest):
                jp = j.copy(); jp[0] = rest[0]; Pp = coords(u, v, z, jp)
                caught += not (Pa.shape == Pp.shape and np.array_equal(Pa, Pp))
            else:
                caught += 1
        out[K] = (same, hsame, caught, len(fr), min(min(p) for p in npick), max(max(p) for p in npick))
        print('K%d: coordinate-identical %d/%d, sha1-identical %d/%d, planted swap caught %d/%d, picks per frame %d-%d' %
              (K, same, len(fr), hsame, len(fr), caught, len(fr), out[K][4], out[K][5]))
    ok = all(v[0] == v[1] == v[2] == v[3] for v in out.values())
    print('PASS' if ok else 'FAIL')
    return out


if __name__ == '__main__':
    main()

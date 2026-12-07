"""T65 (d) frontier, step 2 (MAIN, 7 Dec): self-check + fetch manifest, no contrast and no ms value read.

  python tools/t65_frontier.py            -> self-check (board flat fail counts from committed K100 rows) + manifest

Self-check: whole flat fail counts of grid / cube0.5 / sd / dpp0.5 at K100 over the 1813 board flat frames (31 flights,
plane_frac >= 0.85, fail = no pose or > 25 cm or > 2 deg, kpbench.stats.fail_flags) must equal the board 247/227/295/192.
Any miss -> exit 1, no frontier read (prereg kill). Manifest: which K200/K400 board rows are missing (fetch list for Euler).
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.audit import labels, run_rows, flat_of
from kpbench.data import FLIGHTS, slug
from kpbench.cache import REPO
from kpbench.stats import fail_flags

BOARD = {'grid': 247, 'cube0.5': 227, 'sd': 295, 'dpp0.5': 192}     # flat fails of 1813 (J2b PASS, 2 methods, 13 Nov)


def selfcheck(lab):
    ok, out = True, {}
    for p, want in BOARD.items():
        rows = run_rows('raco_%s_K100_same_lg' % p)
        fl = flat_of(rows, lab); ff = fail_flags(rows)
        got, n = int(ff[fl].sum()), int(fl.sum())
        out[p] = (got, n, len(rows)); ok &= (got == want and n == 1813 and len(rows) == 18571)
        print('K100 %-8s flat fails %d / %d (board %d), rows %d  %s' % (p, got, n, want, len(rows), 'OK' if got == want and n == 1813 else 'MISMATCH'))
    return ok, out


def manifest():
    miss = {}
    for K in (200, 400):
        for p in BOARD:
            d = os.path.join(REPO, 'results', 'runs', 'raco_%s_K%d_same_lg' % (p, K))
            have = [f for f in FLIGHTS if os.path.isfile(os.path.join(d, slug(f) + '.json.gz'))]
            miss['%s_K%d' % (p, K)] = [slug(f) for f in FLIGHTS if f not in have]
            print('K%d %-8s board rows %d/31, missing %d' % (K, p, len(have), 31 - len(have)))
    return miss


if __name__ == '__main__':
    lab = labels(); ok, out = selfcheck(lab); miss = manifest()
    fn = os.path.join(REPO, 'results', 'main', 't65_fetch_manifest.json')
    json.dump({'note': 'board run ids raco_<picker>_K<K>_same_lg; flights missing on the laptop (fetch from Euler with Kinga yes + VPN)',
               'selfcheck_K100': {p: dict(flat_fails=v[0], flat=v[1], rows=v[2]) for p, v in out.items()}, 'missing': miss},
              open(fn, 'w'), indent=1)
    print('self-check', 'PASS' if ok else 'FAIL', '| manifest', fn)
    sys.exit(0 if ok else 1)

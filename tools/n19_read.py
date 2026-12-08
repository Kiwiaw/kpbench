"""N19 reader (T75, SUB4/MAIN): the registered read of results/main/n19_ssc_random_prereg.md, written before any N19 row exists.

  python tools/n19_read.py --prove            -> run the reader on dpp0.5 vs grid board rows (must give 192 vs 247 of 1813)
  python tools/n19_read.py                    -> the N19 read (arms raco_ssc / raco_n15_random K100 vs dpp0.5); refuses if rows fail the recount

Per arm vs dpp0.5 on the 1813 board flat frames (plane_frac >= 0.85; fail = no pose or > 25 cm or > 2 deg):
  whole flat fail counts, paired block-bootstrap difference (kpbench.stats.paired_diff, seed 0), flight sign test (two-sided
  binomial, tied flights dropped), Holm over the arms read together. Recount guard: 18571 rows per arm, same (flight, q) keys
  as dpp0.5, 1813 flat. SSC verdict line and random floor line as registered.
"""
import os, sys, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.audit import labels, run_rows, flat_of, holm
from kpbench.stats import fail_flags, block_ids, paired_diff, per_flight, sign_test

REF = 'raco_dpp0.5_K100_same_lg'
ARMS = {'ssc': 'raco_ssc_K100_same_lg', 'n15_random': 'raco_n15_random_K100_same_lg'}
PROVE = {'grid': 'raco_grid_K100_same_lg'}
BOARD = {'dpp0.5': 192, 'grid': 247}       # flat fails of 1813 (J2b PASS, 13 Nov)
MARGIN, GRID = 18, 247                     # T65 TOST margin (kill <= 210), grid floor line


def sign2(b, w):
    """two-sided binomial sign test p (tied flights already dropped)"""
    return min(1.0, 2 * min(sign_test(b, w), sign_test(w, b)))


def load(rid, key=None):
    rows = run_rows(rid)
    k = [(r[0], r[1]) for r in rows]
    if len(rows) != 18571 or (key is not None and k != key):
        return None, k, rows
    return fail_flags(rows), k, rows


def read(arms, lab):
    fr, key, rows = load(REF)
    assert fr is not None, 'reference rows incomplete'
    fl = flat_of(rows, lab); FL = np.array([r[0] for r in rows]); QS = np.array([r[1] for r in rows])
    assert int(fl.sum()) == 1813, int(fl.sum())
    blocks = block_ids(FL, QS)
    nref = int(fr[fl].sum()); out = {}
    print('%-10s flat fails %d / %d (board %d) %s' % ('dpp0.5', nref, fl.sum(), BOARD['dpp0.5'], 'OK' if nref == BOARD['dpp0.5'] else 'MISMATCH'))
    for name, rid in arms.items():
        fa, k, r = load(rid, key)
        if fa is None:
            print('%-10s REFUSED: %d rows (need 18571, same keys as dpp0.5)' % (name, len(r))); continue
        n = int(fa[fl].sum()); d, lo, hi = paired_diff(fa[fl], fr[fl], blocks[fl], n_boot=10000, seed=0)
        b, w, t = per_flight(fa[fl], fr[fl], FL[fl])           # b = arm better (fewer fails) than dpp0.5
        out[name] = dict(n=n, d=d, lo=lo, hi=hi, b=b, w=w, t=t, p=sign2(b, w))
    if out:
        adj = holm(np.array([v['p'] for v in out.values()]))
        for (name, v), a in zip(out.items(), adj):
            v['holm'] = float(a)
            print('%-10s flat fails %d / 1813 vs dpp0.5 %d: diff %+.2f pt [%+.2f, %+.2f], flights arm better/worse/tied %d/%d/%d, '
                  'sign p2 %.4g, Holm %.4g' % (name, v['n'], nref, v['d'], v['lo'], v['hi'], v['b'], v['w'], v['t'], v['p'], v['holm']))
    return nref, out


def verdict(nref, out):
    if 'ssc' in out:
        s = out['ssc']
        if s['n'] <= nref + MARGIN:
            print('SSC: KILL (%d <= %d): "3D-uniform picking ties the 2D ANMS baseline at K100"; SUB4 rewrites novelty' % (s['n'], nref + MARGIN))
        elif s['lo'] > 0 and s['holm'] < 0.05:
            print('SSC: "dpp0.5 beats the 2D standard baseline" (CI > 0, Holm %.4g)' % s['holm'])
        else:
            print('SSC: neither beat nor tie by the registered rules (no sentence)')
    if 'n15_random' in out:
        r = out['n15_random']
        print('random: floor %d of 1813%s' % (r['n'], ' <= grid 247 -> "score-blind spread alone matches grid"' if r['n'] <= GRID else ''))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--prove', action='store_true'); a = ap.parse_args()
    lab = labels()
    if a.prove:
        nref, out = read(PROVE, lab)
        ok = nref == BOARD['dpp0.5'] and out.get('grid', {}).get('n') == BOARD['grid']
        print('prove', 'PASS' if ok else 'FAIL', '(192 vs 247 of 1813 required)')
        sys.exit(0 if ok else 1)
    nref, out = read(ARMS, lab); verdict(nref, out)

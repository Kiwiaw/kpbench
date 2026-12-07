"""T73 R2 (SUB3, discordant-frame probe): inlier image coverage from a picks + inliers dump (prereg results/sub3/discordant_probe_prereg.md).

Dump (Euler, held; needs VPN + Kinga's yes), tagged so it never touches the board rows:
  PICKS=1 INLIERS=1 MATCHER=lg RUNS="raco:dpp0.5:100:same:t73r2 raco:grid:100:same:t73r2" sbatch euler/run.sbatch
  -> results/runs/raco_{dpp0.5,grid}_K100_same_lg_t73r2/<flight>.json.gz (onplane[q][5] = PnP inliers as pick indices)

  python tools/t73_r2.py --check <dump_run_id> [--board <board_run_id>]   counts only: 6th field valid, len = n_inl,
                                                                            and n_inl / err equal to the board rows per query
  python tools/t73_r2.py --read                                             the registered R2 read (run once, after both checks pass)

Coverage of a query = convex-hull area of the dpp0.5 inlier pixels / image area (640 x 480); < 3 inliers or no pose -> 0.
R2 contrast per flight = median coverage over D minus median over S (D = dpp0.5 success & grid fail, S = both succeed,
board flat frames K100, flights with < 3 D frames excluded); flight bootstrap CI (kpbench.stats.boot_ci, seed 0) + two-sided
flight sign test. Kill: CI includes 0.
"""
import argparse, gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import W, H, slug
from kpbench.cache import REPO
from kpbench.stats import fail_flags, boot_ci, sign_test

RES = os.environ.get('KPBENCH_RESULTS', os.path.join(REPO, 'results'))


def hull_area(P):
    """convex-hull area of 2D points (monotone chain), 0 for < 3 points or collinear"""
    P = np.unique(np.asarray(P, float), axis=0)
    if len(P) < 3:
        return 0.0
    P = P[np.lexsort((P[:, 1], P[:, 0]))]
    def half(pts):
        h = []
        for p in pts:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h
    hull = np.array(half(P)[:-1] + half(P[::-1])[:-1])
    x, y = hull[:, 0], hull[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def load(rid):
    d = os.path.join(RES, 'runs', rid); out = {}
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.json.gz'):
            out[fn[:-8]] = json.load(gzip.open(os.path.join(d, fn), 'rt'))
    return out


def coverage(J, q):
    e = J['onplane'].get(str(q)); inl = e[5] if e is not None and len(e) == 6 else None
    if not inl:
        return 0.0
    P = np.asarray(J['picks'][str(q)], float)[inl]
    return hull_area(P) / (W * H)


def check(rid, board=None):
    """-> (queries, valid 6th field, n_inl equal to board, err equal to board, board queries) ; counts only"""
    D = load(rid); B = load(board) if board else {}; nq = good = same_n = same_e = nb = 0
    for fl, J in D.items():
        R = {str(r[1]): r for r in J['rows']}; Rb = {str(r[1]): r for r in B[fl]['rows']} if fl in B else {}
        for q, r in R.items():
            nq += 1; e = J['onplane'].get(q); idx = e[5] if e is not None and len(e) == 6 else 'missing'
            if r[2] is None:
                good += idx is None
            else:
                good += isinstance(idx, list) and len(idx) == r[6] == len(set(idx)) and all(0 <= i < len(J['picks'][q]) for i in idx)
            if q in Rb:
                nb += 1; same_n += Rb[q][6] == r[6]; same_e += Rb[q][2] == r[2] and Rb[q][3] == r[3]
    return nq, good, same_n, same_e, nb


def read(lab_dir=None):
    A, G = load('raco_dpp0.5_K100_same_lg_t73r2'), load('raco_grid_K100_same_lg_t73r2'); lab_dir = lab_dir or os.path.join(RES, 'labels')
    con, fl_ids, excl = [], [], []
    for fl in sorted(A):
        lab = json.load(open(os.path.join(lab_dir, fl + '.json')))
        ra = {r[1]: r for r in A[fl]['rows']}; rg = {r[1]: r for r in G[fl]['rows']}
        qs = [q for q in ra if q in rg and (lab[str(q)].get('plane_frac') or -1) >= 0.85]
        fa = dict(zip(qs, fail_flags([ra[q] for q in qs]))); fg = dict(zip(qs, fail_flags([rg[q] for q in qs])))
        Dq = [q for q in qs if not fa[q] and fg[q]]; Sq = [q for q in qs if not fa[q] and not fg[q]]
        if len(Dq) < 3 or not Sq:
            excl.append((fl, len(Dq))); continue
        con.append(np.median([coverage(A[fl], q) for q in Dq]) - np.median([coverage(A[fl], q) for q in Sq])); fl_ids.append(fl)
    con = np.array(con); m, lo, hi = boot_ci(con, np.array(fl_ids))
    pos, neg = int((con > 0).sum()), int((con < 0).sum()); p2 = min(1.0, 2 * min(sign_test(pos, neg), sign_test(neg, pos)))
    print('R2 coverage contrast D - S: mean %.4f [%.4f, %.4f] over %d flights, %d up / %d down, sign p2 %.3g; excluded %d flights %s; kill %s'
          % (m / 100, lo / 100, hi / 100, len(con), pos, neg, p2, len(excl), excl, 'MET' if lo <= 0 <= hi else 'not met'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--check'); ap.add_argument('--board'); ap.add_argument('--read', action='store_true')
    ap.add_argument('--selftest', action='store_true'); a = ap.parse_args()
    if a.selftest:
        sq = hull_area([[0, 0], [10, 0], [10, 10], [0, 10], [5, 5]]); tri = hull_area([[0, 0], [4, 0], [0, 3]]); col = hull_area([[0, 0], [1, 1], [2, 2]])
        print('hull self-test square 100 -> %.1f, triangle 6 -> %.1f, collinear 0 -> %.1f' % (sq, tri, col), 'PASS' if (sq, tri, col) == (100, 6, 0) else 'FAIL')
    if a.check:
        nq, good, sn, se, nb = check(a.check, a.board)
        print('%s: %d queries, valid inlier field %d/%d; vs board %s: n_inl equal %d/%d, pose error equal %d/%d' % (a.check, nq, good, nq, a.board, sn, nb, se, nb))
    if a.read:
        read()

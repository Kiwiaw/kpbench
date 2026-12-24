"""PnP-seed checks on one flight (24 Dec 2026): SUB2 seed-0 identity + flips, SUB1 candidate-14 test-retest of log(P).
  python tools/seed_retest.py <results folder with runs/raco_grid_K100_same_lg_inl[-s1|-s2]> [older run folder ...]

flips  : seed 0 vs every older run folder given (row-by-row on shared queries), verdict flips and fails of seeds 1, 2 vs seed 0
         (fail = no pose, > 25 cm or > 2 deg), how many flipping frames are flat (labels plane_frac >= 0.85).
retest : log(P) per frame as tools/sub1_cand14_score.py computes it (schur on the PnP inliers with depth; frames without pose, with
         < 4 such inliers or P <= 0 dropped); prints ONLY the number of frames scored in all three seeds and the Spearman correlation
         between seeds. No value of P and no relation of P to pose failure is printed.
Toy: log(P) ranks over 4 frames seed 0 = 1 2 3 4, seed 1 = 1 3 2 4 -> Spearman 0.8."""
import os, sys, json, gzip
import numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench.cache import REPO
from kpbench.data import FX, FY, CX, CY
from sub1_cand14_score import schur

FL, RID = 'hospital_P041', 'raco_grid_K100_same_lg_inl'


def rd(d):
    return json.load(gzip.open(os.path.join(d, FL + '.json.gz'), 'rt'))


def fail(r):
    return r[2] is None or r[2] > 25 or r[3] > 2


def logp(J):
    """{query: (log P1, log P2, log P3)} for the frames the scorer would score"""
    out = {}
    for r in J['rows']:
        op = J['onplane'].get(str(r[1])); pk = J['picks'].get(str(r[1]))
        if op is None or len(op) < 6 or pk is None or op[5] is None or r[2] is None:
            continue
        ok = [i for i in op[5] if op[4][i] is not None]
        if len(ok) < 4:
            continue
        P = np.array([pk[i] for i in ok], float); z = np.array([op[4][i] for i in ok], float)
        ev = schur(np.stack([(P[:, 0] - CX) * z / FX, (P[:, 1] - CY) * z / FY, z], 1))
        if ev[0] > 0:
            out[r[1]] = np.log([ev[0], ev[0] / len(op[5]), ev[0] / ev[-1]])
    return out


if __name__ == '__main__':
    res = sys.argv[1]; S = [rd(os.path.join(res, 'runs', RID + t)) for t in ('', '-s1', '-s2')]
    lab = json.load(open(os.path.join(REPO, 'results', 'labels', FL + '.json')))
    flat = {int(q) for q, v in lab.items() if (v.get('plane_frac') or 0) >= 0.85}
    R = [{r[1]: r for r in J['rows']} for J in S]; qs = sorted(R[0]); out = dict(rows=len(qs), flat=len(flat & set(qs)))
    out['fails'] = [sum(fail(Rk[q]) for q in qs) for Rk in R]; out['fails_flat'] = [sum(fail(Rk[q]) for q in qs if q in flat) for Rk in R]
    for k in (1, 2):
        fl = [q for q in qs if fail(R[k][q]) != fail(R[0][q])]
        out['seed%d_vs_0' % k] = dict(rows_differ=sum(R[k][q][2:7] != R[0][q][2:7] for q in qs), verdict_flips=len(fl), flips_flat=len(set(fl) & flat),
                                      n_match_differ=sum(R[k][q][5] != R[0][q][5] for q in qs))
    for d in sys.argv[2:]:
        J = json.load(gzip.open(d, 'rt')) if d.endswith('.gz') else rd(d)
        O = {r[1]: r for r in J['rows'] if r[0] in ('hospital/P041', 0) or J.get('flight') == 'hospital/P041'}
        if 'flight' not in J:                              # an eval file holds several flights: keep hospital/P041 rows only
            O = {r[1]: r for r in J['rows'] if r[0] == 'hospital/P041'}
        sh = sorted(set(O) & set(qs)); nc = min(len(O[sh[0]]), len(R[0][sh[0]]))
        out['seed0_vs ' + d[-70:]] = dict(shared=len(sh), rows_differ=sum(O[q][2:nc] != R[0][q][2:nc] for q in sh),
                                          inlier_lists_differ=(sum(J['onplane'][str(q)][5] != S[0]['onplane'][str(q)][5] for q in sh)
                                                               if 'picks' in J and len(J['onplane'][str(sh[0])]) >= 6 else None))
    L = [logp(J) for J in S]; both = sorted(set(L[0]) & set(L[1]) & set(L[2]))
    for name, sub in (('all', both), ('flat', [q for q in both if q in flat])):
        A = np.array([[Lk[q] for q in sub] for Lk in L])   # seed x frame x predictor
        out['retest_' + name] = dict(frames_scored_in_all_3=len(sub), scored_per_seed=[len(Lk) for Lk in L],
                                     spearman={p: [round(float(spearmanr(A[a, :, j], A[b, :, j])[0]), 4) for a, b in ((0, 1), (0, 2), (1, 2))]
                                               for j, p in enumerate(('P1', 'P2', 'P3'))})
    print(json.dumps(out, indent=1))

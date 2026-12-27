"""T95 step 3: candidate 15 / candidate 14 coverage counts from the save-picks MICRO rows (results/main/kill_lines_2026-12-27.md).
    python tools/sub1_cand15_counts.py    -> results/sub1/cand15_counts_2026-12-27.json
Counts only; no value of either metric is printed or stored.
Candidate 15 defined = at least 4 picks with depth. Candidate 14 defined = pose found, at least 4 inliers with depth, eigenvalue > 0.
Toy: 393 frames, 0 with fewer than 4 picks with depth -> candidate 15 defined on 393; 60 without a pose -> candidate 14 on at most 333."""
import os, sys, json, gzip
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench.cache import REPO
from kpbench.stats import fail_flags
from kpbench.data import FX, FY, CX, CY
from sub1_cand14_score import schur

RULES = ['grid', 'sd', 'dpp0.5', 'cube0.5']; REF = {'ret10': [123, 143, 92, 101], 'past4': [187, 195, 169, 173]}

if __name__ == '__main__':
    out = {}
    for m in ('ret10', 'past4'):
        o = {}; d15 = d14 = None
        for p, ref in zip(RULES, REF[m]):
            J = json.load(gzip.open(os.path.join(REPO, 'results', 'eval', 'micro', 'raco_%s_K100_lg_%s_p.json.gz' % (p, m)), 'rt'))
            f = fail_flags(J['rows']); c = dict(flat_fails=int(sum(f)), reproduces=int(sum(f)) == ref, c15_defined=0, c15_undef_pose_fail=0, c15_undef_pose_ok=0,
                                               c14_defined=0, c14_no_pose=0, c14_lt4=0, c14_eig_le0=0, c14_undef_pose_fail=0, c14_undef_pose_ok=0)
            k15, k14 = set(), set()
            for r, x in zip(J['rows'], f):
                op = J['onplane'][r[0]][str(r[1])]; pk = J['picks'][r[0]][str(r[1])]; key = (r[0], r[1])
                if sum(z is not None for z in op[4]) >= 4:
                    c['c15_defined'] += 1; k15.add(key)
                else:
                    c['c15_undef_pose_fail' if x else 'c15_undef_pose_ok'] += 1
                ok = [] if op[5] is None or r[2] is None else [i for i in op[5] if op[4][i] is not None]
                if op[5] is None or r[2] is None: c['c14_no_pose'] += 1; d = False
                elif len(ok) < 4: c['c14_lt4'] += 1; d = False
                else:
                    P = np.array([pk[i] for i in ok], float); z = np.array([op[4][i] for i in ok], float)
                    d = bool(schur(np.stack([(P[:, 0] - CX) * z / FX, (P[:, 1] - CY) * z / FY, z], 1))[0] > 0); c['c14_eig_le0'] += not d
                if d: c['c14_defined'] += 1; k14.add(key)
                else: c['c14_undef_pose_fail' if x else 'c14_undef_pose_ok'] += 1
            o[p] = c; d15 = k15 if d15 is None else d15 & k15; d14 = k14 if d14 is None else d14 & k14
        o['c15_defined_all_four'] = len(d15); o['c14_defined_all_four'] = len(d14); out[m] = o
    json.dump(out, open(os.path.join(REPO, 'results', 'sub1', 'cand15_counts_2026-12-27.json'), 'w'), indent=1); print(json.dumps(out, indent=1))

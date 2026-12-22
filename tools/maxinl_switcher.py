"""MAIN 22 Dec: realisable max-inlier switcher + leave-4-flights-out re-score, from the J2 row mirror (keypoint-gap-agent results/main/j2_rows).
usage: python tools/maxinl_switcher.py <j2_rows dir> <out.json>. Rule and kill line: results/main/maxinl_switcher_2026-12-22.md."""
import json, glob, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kpbench.stats import paired_diff, block_ids, sign_test, per_flight
D = sys.argv[1]; P = ['dpp0.5', 'cube0.5', 'grid', 'sd']; MICRO = ['oldtown_P001', 'hospital_P041']
OUT4 = ['hospital_P041', 'oldtown_P001', 'oldtown_P007', 'hospital_P043']
def bad(r): return r is None or r[2] is None or r[3] is None or r[2] > 25 or r[3] > 2
def ninl(r): return -1 if r is None or r[2] is None or r[6] is None else r[6]
fl, q_, flat, F = [], [], [], {k: [] for k in P + ['pair', 'four']}; miss = {p: 0 for p in P}
for lf in sorted(glob.glob(D + '/labels_*.json')):
    T = os.path.basename(lf)[7:-5]
    if not all(os.path.exists(f'{D}/{p}_{T}.json') for p in P): continue
    pf = {int(k): v['plane_frac'] for k, v in json.load(open(lf)).items()}
    R = {p: {r[1]: r for r in json.load(open(f'{D}/{p}_{T}.json'))['rows']} for p in P}
    for q in sorted(set().union(*R.values())):
        rows = [R[p].get(q) for p in P]
        for p, r in zip(P, rows):
            miss[p] += r is not None and r[2] is not None and r[6] is None; F[p].append(bad(r))
        F['pair'].append(bad(rows[int(np.argmax([ninl(r) for r in rows[:2]]))]))      # argmax keeps the first on ties
        F['four'].append(bad(rows[int(np.argmax([ninl(r) for r in rows]))]))
        fl.append(T); q_.append(q); flat.append((pf.get(q) or 0) >= 0.85)
fl = np.array(fl); q_ = np.array(q_); flat = np.array(flat); F = {k: np.array(v, float) for k, v in F.items()}
bl = block_ids(fl, q_); notm = ~np.isin(fl, MICRO); keep = ~np.isin(fl, OUT4)
out = dict(n_all=int(len(fl)), n_flat=int(flat.sum()), posed_rows_without_n_inl=miss, arms={})
for k in F:
    b, w, t = per_flight(F[k][flat], F['dpp0.5'][flat], fl[flat])
    out['arms'][k] = dict(flat=int(F[k][flat].sum()), all=int(F[k].sum()), flat_no_micro=int(F[k][flat & notm].sum()),
                          flights_bwt=[b, w, t], flat_diff=[round(x, 2) for x in paired_diff(F[k][flat], F['dpp0.5'][flat], bl[flat])],
                          all_diff=[round(x, 2) for x in paired_diff(F[k], F['dpp0.5'], bl)])
lo = {}
for name, m in (('31', flat), ('27', flat & keep)):
    b, w, t = per_flight(F['grid'][m], F['dpp0.5'][m], fl[m])
    lo[name] = dict(n=int(m.sum()), grid=int(F['grid'][m].sum()), dpp=int(F['dpp0.5'][m].sum()),
                    diff=[round(x, 2) for x in paired_diff(F['grid'][m], F['dpp0.5'][m], bl[m])],
                    diff_10k=[round(x, 2) for x in paired_diff(F['grid'][m], F['dpp0.5'][m], bl[m], n_boot=10000)],   # published interval uses 10000
                    flights=int(len(set(fl[m]))),
                    grid_better_worse_tied=[b, w, t], sign_p_dpp_better=round(sign_test(w, b), 4))
out['grid_minus_dpp'] = lo
print(json.dumps(out, indent=1)); json.dump(out, open(sys.argv[2], 'w'), indent=1)

# Second method, pure python (no kpbench import): rep5 cells + oracle floor from the J2 row mirror (keypoint-gap-agent results/main/j2_rows).
import json, glob, os, sys
D = sys.argv[1]; P = ['dpp0.5', 'cube0.5', 'grid', 'sd']
def bad(r): return r is None or r[2] is None or r[3] is None or r[2] > 25 or r[3] > 2
rep = {p: [0.0, 0] for p in P}; fl = {}; tot = {p: 0 for p in P}; nflat = 0
for lf in sorted(glob.glob(D + '/labels_*.json')):
    T = os.path.basename(lf)[7:-5]
    if not all(os.path.exists(f'{D}/{p}_{T}.json') for p in P): continue
    pf = {int(k): v['plane_frac'] for k, v in json.load(open(lf)).items()}
    R = {p: {r[1]: r for r in json.load(open(f'{D}/{p}_{T}.json'))['rows']} for p in P}
    c = dict(n=0, all4=0, dc=0, ds=0, dg=0, any_rescue=0, **{p: 0 for p in P})
    for p in P:
        for r in R[p].values():
            if r[8] is not None: rep[p][0] += r[8]; rep[p][1] += 1
    for q in set().union(*R.values()):
        if (pf.get(q) or 0) < 0.85: continue
        f = {p: bad(R[p].get(q)) for p in P}; c['n'] += 1
        for p in P: c[p] += f[p]
        c['all4'] += all(f.values()); c['dc'] += f['dpp0.5'] and f['cube0.5']
        c['ds'] += f['dpp0.5'] and f['sd']; c['dg'] += f['dpp0.5'] and f['grid']
    fl[T] = c
S = {k: sum(c[k] for c in fl.values()) for k in next(iter(fl.values()))}
out = dict(rep5={p: round(rep[p][0] / rep[p][1], 4) for p in P}, rep5_n={p: rep[p][1] for p in P}, flat=S, flights=fl)
print(json.dumps({k: out[k] for k in ('rep5', 'rep5_n', 'flat')}))
json.dump(out, open(sys.argv[2], 'w'), indent=1)

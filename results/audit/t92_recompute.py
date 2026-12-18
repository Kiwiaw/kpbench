import os, json, gzip, numpy as np, sys
sys.path.insert(0, '.')
from kpbench.data import FLIGHTS, slug
from kpbench.stats import fail_flags, block_ids, boot_ci, paired_diff
R='results'
lab = {f: json.load(open(os.path.join(R,'labels', slug(f)+'.json'))) for f in FLIGHTS}
def load(p):
    rows, fl, pf = [], [], []
    for f in FLIGHTS:
        j = json.load(gzip.open(os.path.join(R,'runs','raco_%s_K100_same_lg'%p, slug(f)+'.json.gz'),'rt'))
        rows += j['rows']; fl += [f]*len(j['rows']); pf += [lab[f][str(r[1])].get('plane_frac') or 0 for r in j['rows']]
    return rows, np.array(fl), np.array(pf)
out = {}
D = {}
for p in ['dpp0.5','cube0.5','grid','sd']:
    rows, fl, pf = load(p)
    col0 = set(r[0] for r in rows)
    q = [r[1] for r in rows]
    F = fail_flags(rows)
    bold = block_ids([r[0] for r in rows], q); bnew = block_ids(fl, q)
    D[p] = (F, fl, q, pf, bold, bnew)
    print(p, 'n', len(rows), 'col0 distinct', len(col0), list(col0)[:3], 'flights', len(set(fl)), 'blocks old', len(set(bold)), 'new', len(set(bnew)))
    for k, m in (('all', np.ones(len(F),bool)), ('flat', pf>=0.85), ('vflat', pf>=0.95)):
        o = boot_ci(F[m], bold[m]); n = boot_ci(F[m], bnew[m]); n10 = boot_ci(F[m], bnew[m], n_boot=10000)
        out[(p,k)] = (o, n, n10, int(m.sum()), int(F[m].sum()))
        print('  %-5s n %5d fails %4d  old %.3f [%.3f,%.3f]  new %.3f [%.3f,%.3f]  new10k [%.3f,%.3f]  shift lo %+.3f hi %+.3f' % (k, m.sum(), F[m].sum(), *o, *n, n10[1], n10[2], n[1]-o[1], n[2]-o[2]))
# paired dpp0.5 vs others on flat
F0, fl0, q0, pf0, bo0, bn0 = D['dpp0.5']
for p in ['grid','cube0.5','sd']:
    F1, fl1, q1, *_ = D[p]
    assert list(q1)==list(q0) and list(fl1)==list(fl0)
    m = pf0>=0.85
    o = paired_diff(F1[m], F0[m], bo0[m]); n = paired_diff(F1[m], F0[m], bn0[m]); n10 = paired_diff(F1[m], F0[m], bn0[m], n_boot=10000)
    print('paired flat %s - dpp0.5: %+.3f old [%+.3f,%+.3f] new [%+.3f,%+.3f] new10k [%+.3f,%+.3f]' % (p, o[0], o[1], o[2], n[1], n[2], n10[1], n10[2]))

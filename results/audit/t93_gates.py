"""T93 step 1: recompute gate CIs with true flight blocks (flight = file name), per-flight diff tables.
Read-only on results/gates and run rows; stats.py / splits untouched. Run from repo root."""
import os, sys, json, gzip, glob, numpy as np
sys.path.insert(0, '.')
from kpbench.gate import split_info, labels
from kpbench.data import slug
from kpbench.splits import FLAT
from kpbench.stats import fail_flags, block_ids, gate as gate_rule

def find(rid):
    for r in ('runs', 'runs_gate'):
        if os.path.isdir(os.path.join('results', r, rid)): return r
gates = sorted(glob.glob('results/gates/*__vs__*.json'))
order = sys.argv[1:] or [os.path.basename(g) for g in gates]
rep = []
for name in order:
    g = json.load(open(os.path.join('results/gates', name)))
    cand, inc, split = g['cand'], g['inc'], g['split']
    rc, ri = find(cand), find(inc)
    if not (rc and ri):
        rep.append(dict(gate=name, status='rows not local')); continue
    flights = split_info(split)[0]
    try:
        fa, fb, fl, qs, flat, col0 = [], [], [], [], [], set()
        for f in flights:
            ja = json.load(gzip.open(os.path.join('results', rc, cand, slug(f) + '.json.gz'), 'rt'))['rows']
            jb = json.load(gzip.open(os.path.join('results', ri, inc, slug(f) + '.json.gz'), 'rt'))['rows']
            assert [r[1] for r in ja] == [r[1] for r in jb]
            lab = labels(f); col0 |= {r[0] for r in ja}
            fa.append(fail_flags(ja)); fb.append(fail_flags(jb))
            for r in ja:
                pf = lab[str(r[1])].get('plane_frac'); fl.append(f); qs.append(r[1]); flat.append(pf is not None and pf >= FLAT)
    except Exception as e:
        rep.append(dict(gate=name, status='rows incomplete: %r' % e)); continue
    fa, fb, fl, qs, flat = np.concatenate(fa), np.concatenate(fb), np.array(fl), np.array(qs), np.array(flat)
    new = gate_rule(fa, fb, fl, qs, flat)
    bad = gate_rule(fa, fb, np.zeros(len(fl), int), qs, flat)        # T92 defect: all rows flight 0
    pf = [(f, int(flat[fl == f].sum()), int(fa[flat & (fl == f)].sum()), int(fb[flat & (fl == f)].sum())) for f in flights]
    verdict = lambda d: (d['route_A'] or d['route_B']) and d['guard_rel'] and d['guard_all']
    rep.append(dict(gate=name, status='ok', split=split, n_flat=int(flat.sum()), col0=sorted(col0)[:3], n_blocks=len(set(block_ids(fl, qs)[flat])),
                    stored=g['flat_diff'], recomputed=new['flat_diff'], flight0=bad['flat_diff'], stored_all=g['all_diff'], recomputed_all=new['all_diff'],
                    fl_bwt=(new['flights_better'], new['flights_worse'], new['flights_tied']), stored_bwt=(g['flights_better'], g['flights_worse'], g['flights_tied']),
                    win_stored=g.get('win'), win_new=bool(verdict(new)), per_flight=pf))
json.dump(rep, open('results/audit/t93_gates_2026-12-19.json', 'w'), indent=1)
for r in rep:
    if r['status'] != 'ok': print(r['gate'][:90], '|', r['status'][:80]); continue
    print('%s\n  flat n %d blocks %d col0 %s | stored %+.2f [%+.2f,%+.2f] recomputed [%+.2f,%+.2f] flight0 [%+.2f,%+.2f] | all stored hi %+.2f new hi %+.2f | b/w/t %s vs %s | win %s -> %s' % (
        r['gate'][:110], r['n_flat'], r['n_blocks'], r['col0'], *r['stored'], *r['recomputed'][1:], *r['flight0'][1:], r['stored_all'][2], r['recomputed_all'][2], r['fl_bwt'], r['stored_bwt'], r['win_stored'], r['win_new']))

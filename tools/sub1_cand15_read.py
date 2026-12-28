"""T95: the single value read of candidate 15 (look 13) on the 8 save-picks MICRO rows of 27 Dec.
    python tools/sub1_cand15_read.py      -> results/sub1/cand15_read_2026-12-28.json
Rules fixed in results/main/kill_lines_2026-12-28.md (SUB1 block) before this script printed a value.
Candidate 15 = P2 = smallest eigenvalue of the camera-centre Schur block of H = sum J^T J over the PICKS with depth, divided by
the number of picks with depth (tools/sub1_cand14_score.schur; no inlier, no estimated pose). Higher = better constrained.
Toy: 100 picks, 97 with depth, lambda_min 1940 -> P2 = 20. A frame without a pose stays in, with n_inl = 0.
Contrasts grid vs sd and dpp0.5 vs sd, per map setting:
  rule 1  flat fail ~ log(1 + n_inl) with and without log(P2), leave-one-flight-out, pooled over the two rules: dAUROC >= 0.01
          and flight-bootstrap one-sided lower bound > 0
  rule 2  d = P2(uniform) - P2(sd) per frame, 20-frame block bootstrap z >= 2.5
  rule 3  frames where exactly one of the two fails: the passing side has the higher P2 in >= 70 %, sign test p < 0.05
Holm over the 2 contrasts of a setting. MICRO has 2 flights, so every flight-level interval is a screening number."""
import os, sys, json, gzip
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench.cache import REPO
from kpbench.stats import fail_flags
from kpbench.data import FX, FY, CX, CY
from kpbench.sub1_ferranti import lofo
from kpbench.sub1 import boot_se
from sub1_cand14_score import schur, auroc, holm, flight_boot

RULES = ['grid', 'sd', 'dpp0.5', 'cube0.5']; REF = {'ret10': [123, 143, 92, 101], 'past4': [187, 195, 169, 173]}
CONTRASTS = [('grid', 'sd'), ('dpp0.5', 'sd')]


def load(p, m):
    """-> {(flight, q): (fail, n_inl, P2)} for the flat frames of one rule and map setting"""
    J = json.load(gzip.open(os.path.join(REPO, 'results', 'eval', 'micro', 'raco_%s_K100_lg_%s_p.json.gz' % (p, m)), 'rt'))
    out = {}
    for r, x in zip(J['rows'], fail_flags(J['rows'])):
        op = J['onplane'][r[0]][str(r[1])]; pk = J['picks'][r[0]][str(r[1])]
        ok = [i for i, z in enumerate(op[4]) if z is not None]
        if len(ok) < 4:
            raise RuntimeError('undefined frame %s %d (27 Dec count was 0)' % (r[0], r[1]))
        P = np.array([pk[i] for i in ok], float); z = np.array([op[4][i] for i in ok], float)
        ev = schur(np.stack([(P[:, 0] - CX) * z / FX, (P[:, 1] - CY) * z / FY, z], 1))
        out[(r[0], r[1])] = (bool(x), int(r[6] or 0), float(ev[0]) / len(ok))
    return out


def rule1(D, rng, nb=2000):
    """D: list of per-rule dicts pooled -> (dAUROC, lower 2.5 % over flight resamples, p)"""
    fl = np.array([k[0] for d in D for k in d]); y = np.array([v[0] for d in D for v in d.values()], float)
    ln = np.log1p(np.array([v[1] for d in D for v in d.values()], float)); lp = np.log(np.array([v[2] for d in D for v in d.values()], float))
    ok = y == 0; base = lofo(fl, ln[:, None], y); full = lofo(fl, np.stack([ln, lp], 1), y)
    d = lambda i: auroc(-full[i], ok[i]) - auroc(-base[i], ok[i])
    bs = flight_boot(fl, d, rng, nb)
    return float(d(np.arange(len(y)))), float(np.nanquantile(bs, 0.025)), float(np.mean(bs <= 0)), float(auroc(lp, ok))


if __name__ == '__main__':
    from scipy.stats import binomtest, norm
    rng = np.random.default_rng(0); out = {}
    for m in ('ret10', 'past4'):
        T = {p: load(p, m) for p in RULES}; o = {'per_rule': {}, 'contrast': {}}
        for p, ref in zip(RULES, REF[m]):
            f = np.array([v[0] for v in T[p].values()]); P = np.array([v[2] for v in T[p].values()])
            if int(f.sum()) != ref:
                raise RuntimeError('FREEZE: %s %s flat fails %d, stored %d' % (p, m, f.sum(), ref))
            if not (P > 0).all():
                raise RuntimeError('non-positive P2 in %s %s: log undefined' % (p, m))
            d, lo, pv, a = rule1([T[p]], rng)
            o['per_rule'][p] = dict(n=len(f), fails=int(f.sum()), median_pass=round(float(np.median(P[~f])), 3), median_fail=round(float(np.median(P[f])), 3),
                                    auroc_P2=round(a, 4), within_rule_dauroc=round(d, 4), within_rule_lo=round(lo, 4))
        p1, p2, p3 = {}, {}, {}
        for un, st in CONTRASTS:
            k = '%s|%s' % (un, st); c = {}
            d, lo, pv, _ = rule1([T[un], T[st]], rng); p1[k] = pv; c['rule1'] = dict(dauroc=round(d, 4), lo=round(lo, 4), p=round(pv, 4))
            keys = sorted(T[un]); a = np.array([T[un][x][2] for x in keys]); b = np.array([T[st][x][2] for x in keys])
            fa = np.array([T[un][x][0] for x in keys]); fb = np.array([T[st][x][0] for x in keys])
            _, inv = np.unique(['%s:%d' % (x[0], x[1] // 20) for x in keys], return_inverse=True)
            z = float((a - b).mean() / boot_se(a - b, inv)); p2[k] = float(norm.sf(z)); c['rule2'] = dict(d_mean=round(float((a - b).mean()), 3), z=round(z, 2))
            one = fa != fb; good = np.where(~fa[one], a[one], b[one]); bad = np.where(~fa[one], b[one], a[one])
            win = int((good > bad).sum()); n = int((good != bad).sum())
            p3[k] = float(binomtest(win, n, alternative='greater').pvalue) if n else 1.0
            c['rule3'] = dict(n=int(one.sum()), wins=win, share=round(win / n, 3) if n else None, p=round(p3[k], 4))
            o['contrast'][k] = c
        h1, h2, h3 = holm(p1, 0.025), holm(p2, 0.025), holm(p3, 0.05)
        for k, c in o['contrast'].items():
            c['rule1']['ok'] = bool(c['rule1']['dauroc'] >= 0.01 and c['rule1']['lo'] > 0 and h1[k])
            c['rule2']['ok'] = bool(c['rule2']['z'] >= 2.5 and h2[k])
            c['rule3']['ok'] = bool((c['rule3']['share'] or 0) >= 0.70 and h3[k])
        o['pass'] = bool(all(c[r]['ok'] for c in o['contrast'].values() for r in ('rule1', 'rule2', 'rule3')))
        out[m] = o
    sign = {k: dict(rule1_same_sign=bool(np.sign(out['ret10']['contrast'][k]['rule1']['dauroc']) == np.sign(out['past4']['contrast'][k]['rule1']['dauroc'])),
                    rule2_same_sign=bool(np.sign(out['ret10']['contrast'][k]['rule2']['d_mean']) == np.sign(out['past4']['contrast'][k]['rule2']['d_mean'])))
            for k in out['ret10']['contrast']}
    out['sign'] = sign
    out['verdict'] = 'PASS (screening flag)' if out['ret10']['pass'] and out['past4']['pass'] and all(all(v.values()) for v in sign.values()) else 'KILL'
    json.dump(out, open(os.path.join(REPO, 'results', 'sub1', 'cand15_read_2026-12-28.json'), 'w'), indent=1); print(json.dumps(out, indent=1))

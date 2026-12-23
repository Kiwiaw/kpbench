"""SUB1 candidate 14 real-row scorer, rule 5 + n_inl-bin control (engineer 2026-12-21, T95; prereg results/sub1/cand14_realrow_prereg_2026-12-19.json
+ cand14_bins_addendum_2026-12-20.md). Rules 1-4 of the 11 Dec prereg added 22 Dec (before any real value was read).

  python tools/sub1_cand14_score.py --res RESULTS_DIR [--K 100] [--micro] [--smoke] RUN_ID [RUN_ID ...]
  python tools/sub1_cand14_score.py --selftest        planted effect must PASS every rule, planted null must fail (no real row read)

Rows must come from kpbench.run --save-picks --save-inliers. Per flat query (plane_frac >= 0.85): fail = kpbench.stats rule
(no pose, > 25 cm or > 2 deg); predictors from the centre Schur block S of H = sum over inliers J^T J (sub1_cand14_dryrun.hess):
P1 = lambda_min(S), P2 = P1 / n_inl, P3 = lambda_min(S) / lambda_max(S); comparator rep5 (row column 8).
No-pose queries are dropped from every AUROC (primary rule). AUROC = P(score of a success > score of a fail).
Rule 5: AUROC(P) - AUROC(rep5) on the same queries, flight bootstrap (resample flights), Holm over P1-P3, one-sided lower bound > 0.
Bin control: same contrast inside n_inl bins 1-2 (edges 28 / 49 at K100, x K/100 otherwise); gain must survive in at least one.
Rules 1-4 (11 Dec, keypoint-gap-agent results/sub1/REPORT_sub1_close.md; Holm sizes from the 19 Dec addendum: 3 for rules 1, 4, 5 and
3 predictors x 2 contrasts = 6 for rules 2, 3; contrasts dpp0.5 vs sd and dpp0.5 vs grid; flight = file name; no-pose queries dropped):
  1 adds over inlier count: pooled over the run ids, leave-one-flight-out logistic (kpbench.sub1_ferranti.lofo) of fail on log(1 + n_inl)
    with and without log(P): dAUROC >= 0.01 and flight-bootstrap one-sided lower bound > 0 (LOFO scores fixed, flights resampled).
    log(P) is the one choice the prereg leaves open (P spans decades); fixed here before any real value.
  2 uniform lowers error: d_q = P(dpp0.5) - P(other) on flat queries posed by both, 20-frame block bootstrap z >= 2.5 and Holm on its p.
  3 picker-level link: flat queries posed by both where exactly one fails: the good side has the higher P in >= 70 % (ties dropped),
    sign-test p < 0.05 after Holm.
  4 beyond rep5 and inlier count: AUROC(P) - AUROC(rep5) and AUROC(P) - AUROC(log n_inl), both flight-bootstrap lower bounds > 0
    (p = the larger of the two one-sided p, Holm over 3).
A predictor passes only with rules 1, 4, 5 and rules 2, 3 on BOTH contrasts, plus the bin control. Output also gives the no-pose drop rate per run id.
--smoke prints coverage and whether every number is finite, never a value (prereg frozen until the analyst read).
"""
import argparse, gzip, json, os, sys
import numpy as np
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, REPO); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench.data import FX, FY, CX, CY, slug   # noqa: E402
PRED = ('P1', 'P2', 'P3')


def schur(X):
    """camera-frame inlier points (n, 3) -> eigenvalues of the rotation-marginalised centre block S (ascending)"""
    x, y, z = X.T
    dpu = np.stack([FX / z, 0 * z, -FX * x / z ** 2], 1); dpv = np.stack([0 * z, FY / z, -FY * y / z ** 2], 1)
    J = np.concatenate([np.concatenate([np.cross(X, dpu), -dpu], 1), np.concatenate([np.cross(X, dpv), -dpv], 1)])
    H = J.T @ J
    S = H[3:, 3:] - H[3:, :3] @ np.linalg.solve(H[:3, :3], H[3:, :3].T)
    return np.linalg.eigvalsh(S)


def auroc(s, ok):
    """P(s of a success > s of a fail), ties half; nan if one class is empty"""
    a, b = s[ok], s[~ok]
    if len(a) == 0 or len(b) == 0:
        return np.nan
    r = np.argsort(np.argsort(np.concatenate([a, b]), kind='stable')).astype(float)
    allv = np.concatenate([a, b]); _, inv, cnt = np.unique(allv, return_inverse=True, return_counts=True)
    r = np.bincount(inv, r) / cnt; r = r[inv] + 1                      # mid-ranks
    return (r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))


def load(res, rids, K, micro):
    lab = {}; T = []
    keep = json.load(open(os.path.join(REPO, 'splits.json')))['micro'] if micro else None
    cov = dict(n_flat=0, no_pose=0, no_field=0, lt4=0, p_le0=0, per_run={})
    for rid in rids:
        cr = cov['per_run'][rid] = dict(n_flat=0, no_pose=0)
        d = os.path.join(res, 'runs', rid)
        for fn in sorted(f for f in os.listdir(d) if f.endswith('.json.gz')):
            J = json.load(gzip.open(os.path.join(d, fn), 'rt')); fl = J['flight']
            if fl not in lab:
                lab[fl] = json.load(open(os.path.join(REPO, 'results', 'labels', slug(fl) + '.json')))
            for r in J['rows']:
                q = r[1]
                if keep is not None and q not in set(keep.get(fl, [])):
                    continue
                if (lab[fl].get(str(q), {}).get('plane_frac') or 0) < 0.85:
                    continue
                cov['n_flat'] += 1; cr['n_flat'] += 1
                op = (J.get('onplane') or {}).get(str(q)); pk = (J.get('picks') or {}).get(str(q))
                if op is None or len(op) < 6 or pk is None:
                    cov['no_field'] += 1; continue
                if op[5] is None or r[2] is None:
                    cov['no_pose'] += 1; cr['no_pose'] += 1; continue                           # dropped from every AUROC (primary)
                ok = [i for i in op[5] if op[4][i] is not None]
                if len(ok) < 4:
                    cov['lt4'] += 1; continue
                P = np.array([pk[i] for i in ok], float); z = np.array([op[4][i] for i in ok], float)
                X = np.stack([(P[:, 0] - CX) * z / FX, (P[:, 1] - CY) * z / FY, z], 1)
                ev = schur(X); fail = r[2] > 25 or r[3] > 2
                if not ev[0] > 0:                          # 23 Dec addendum: P <= 0 (or not finite) has no log(P): dropped and counted
                    cov['p_le0'] += 1; continue
                T.append((rid, fl, not fail, r[8], len(op[5]), ev[0], ev[0] / len(op[5]), ev[0] / ev[-1], q))
    return T, cov


def holm(ps, alpha):
    """step-down Holm: {key: p} -> {key: pass}; stops at the first p above alpha / (m - k)"""
    out = {k: False for k in ps}; m = len(ps)
    for k, key in enumerate(sorted(ps, key=ps.get)):
        if not ps[key] <= alpha / (m - k):
            break
        out[key] = True
    return out


def picker_of(rid):
    return rid.split('_')[1]


def flight_boot(fl, f, rng, nb):
    """bootstrap draws of f(index array) with flights resampled"""
    U = np.unique(fl); G = {x: np.flatnonzero(fl == x) for x in U}
    return np.array([f(np.concatenate([G[x] for x in rng.choice(U, len(U))])) for _ in range(nb)])


def rules14(T, rng, nb=2000, contrasts=('sd', 'grid'), uniform='dpp0.5'):
    """rules 1-4 on the tuples of load(): {rule: {key: dict(..., ok=bool)}}; keys P or 'P|other'"""
    from scipy.stats import binomtest, norm
    from kpbench.sub1_ferranti import lofo
    from kpbench.sub1 import boot_se
    fl = np.array([t[1] for t in T]); ok = np.array([t[2] for t in T]); y = (~ok).astype(float)
    rep = np.array([np.nan if t[3] is None else t[3] for t in T], float); ln = np.log1p(np.array([t[4] for t in T], float))
    P = {p: np.array([t[5 + j] for t in T], float) for j, p in enumerate(PRED)}
    R = {1: {}, 2: {}, 3: {}, 4: {}}
    base = lofo(fl, ln[:, None], y); p1 = {}; p4 = {}
    for p in PRED:
        full = lofo(fl, np.stack([ln, np.log(np.maximum(P[p], 1e-300))], 1), y)
        d = lambda i: auroc(-full[i], ok[i]) - auroc(-base[i], ok[i])
        pt = d(np.arange(len(T))); bs = flight_boot(fl, d, rng, nb); p1[p] = float(np.mean(bs <= 0))
        R[1][p] = dict(d_auroc=float(pt), lo=float(np.nanquantile(bs, 0.025)))
        m = np.flatnonzero(np.isfinite(rep)); s = P[p]
        da = lambda i: auroc(s[i], ok[i]) - auroc(rep[i], ok[i]); db = lambda i: auroc(s[i], ok[i]) - auroc(ln[i], ok[i])
        ba = flight_boot(fl[m], lambda i: da(m[i]), rng, nb); bb = flight_boot(fl, db, rng, nb)
        p4[p] = float(max(np.mean(ba <= 0), np.mean(bb <= 0)))
        R[4][p] = dict(vs_rep5=float(da(m)), lo_rep5=float(np.nanquantile(ba, 0.025)), vs_ninl=float(db(np.arange(len(T)))), lo_ninl=float(np.nanquantile(bb, 0.025)))
    h1 = holm(p1, 0.025); h4 = holm(p4, 0.025)
    for p in PRED:
        R[1][p]['ok'] = bool(R[1][p]['d_auroc'] >= 0.01 and h1[p]); R[4][p]['ok'] = bool(h4[p])
    by = {}
    for i, t in enumerate(T):
        by.setdefault(picker_of(t[0]), {})[(t[1], t[8])] = i
    p2 = {}; p3 = {}
    for o in contrasts:
        keys = sorted(set(by.get(uniform, {})) & set(by.get(o, {})))
        ia = np.array([by[uniform][k] for k in keys], int); ib = np.array([by[o][k] for k in keys], int)
        _, inv = np.unique(['%s:%d' % (k[0], k[1] // 20) for k in keys], return_inverse=True)
        one = ok[ia] != ok[ib] if len(keys) else np.zeros(0, bool)
        for p in PRED:
            k = '%s|%s' % (p, o)
            if not len(keys):
                R[2][k] = dict(n=0, ok=False); R[3][k] = dict(n=0, ok=False); p2[k] = p3[k] = 1.0; continue
            d = P[p][ia] - P[p][ib]; z = float(d.mean() / boot_se(d, inv)); p2[k] = float(norm.sf(z))
            R[2][k] = dict(n=len(keys), d_mean=float(d.mean()), z=z)
            good = np.where(ok[ia][one], P[p][ia][one], P[p][ib][one]); bad = np.where(ok[ia][one], P[p][ib][one], P[p][ia][one])
            win = int((good > bad).sum()); n = int((good != bad).sum())
            p3[k] = float(binomtest(win, n, alternative='greater').pvalue) if n else 1.0
            R[3][k] = dict(n=int(one.sum()), share=win / n if n else None)
    h2 = holm(p2, 0.025); h3 = holm(p3, 0.05)
    for k in p2:
        R[2][k]['ok'] = bool(R[2][k].get('z', 0) >= 2.5 and h2[k]); R[3][k]['ok'] = bool((R[3][k].get('share') or 0) >= 0.70 and h3[k])
    return R


def verdict(R, r5, contrasts=('sd', 'grid')):
    """{P: pass} = rules 1, 4, 5 and rules 2, 3 on every contrast"""
    return {p: bool(R[1][p]['ok'] and R[4][p]['ok'] and r5[p][2] and all(R[2]['%s|%s' % (p, o)]['ok'] and R[3]['%s|%s' % (p, o)]['ok'] for o in contrasts))
            for p in PRED}


def synth(effect, rng, nfl=31, nq=60, count=True):
    """synthetic tuples for dpp0.5 / sd / grid: latent pose-geometry g drives failure (effect) or nothing (null); rep5 is noise.
    count=False also removes the inlier-count effect on failure (pure null); with count=True the null still lets P1 = P2 x n_inl
    restate the count, which rule 5 alone cannot see and rules 1 and 4 must reject."""
    T = []
    for f in range(nfl):
        ninl = rng.integers(8, 90, nq); hard = rng.normal(0, 1, nq) + rng.normal(0, 0.5)
        for pk, shift in (('dpp0.5', 0.8), ('sd', 0.0), ('grid', 0.2)):
            g = rng.normal(shift if effect else 0.0, 1, nq)
            lo = 0.5 * hard - (0.03 * (ninl - 40) if count else 0.0) - (1.6 * g if effect else 0.0) - 1.0
            fail = rng.random(nq) < 1 / (1 + np.exp(-lo)); p2 = np.exp(g + rng.normal(0, 0.2, nq))
            for q in range(nq):
                T.append(('raco_%s_K100_same_lg_inl' % pk, 'syn/P%03d' % f, not fail[q], float(rng.random()), int(ninl[q]),
                          p2[q] * ninl[q], p2[q], p2[q] / 50.0, q))
    return T


def selftest():
    res = {}
    for name, eff, cnt in (('planted effect', True, True), ('planted null', False, False), ('count-only null', False, True)):
        rng = np.random.default_rng(1); T = synth(eff, rng, count=cnt)
        R = rules14(T, rng, 300); r5 = holm_lower(contrast(T, None, rng, 300)); v = verdict(R, r5)
        res[name] = v; res[name + ' rules'] = [x['ok'] for r in R.values() for x in r.values()] + [x[2] for x in r5.values()]
        print('%s: n %d fails %d | pass per predictor %s' % (name, len(T), sum(not t[2] for t in T), v))
        for r in (1, 2, 3, 4):
            print('  rule %d: %s' % (r, ' '.join('%s=%s' % (k, 'ok' if x['ok'] else 'no') for k, x in R[r].items())))
        print('  rule 5: %s' % ' '.join('%s=%s' % (p, 'ok' if x[2] else 'no') for p, x in r5.items()))
    good = (all(res['planted effect'].values()) and not any(res['planted null rules'])      # pure null: no rule passes for any predictor
            and not any(res['count-only null'].values()))                                    # count-only: no predictor passes overall
    print('SELFTEST %s' % ('PASS' if good else 'FAIL (scorer bug: the read stays blocked)'))
    return good


def contrast(T, idx, rng, nb=2000):
    """rule-5 diffs per predictor: point and flight-bootstrap draws of AUROC(P) - AUROC(rep5)"""
    fl = np.array([t[1] for t in T]); ok = np.array([t[2] for t in T]); rep = np.array([np.nan if t[3] is None else t[3] for t in T], float)
    m = np.isfinite(rep); out = {}
    U = np.unique(fl); G = {f: np.flatnonzero((fl == f) & m) for f in U}
    for j, p in enumerate(PRED):
        s = np.array([t[5 + j] for t in T], float)
        pt = auroc(s[m], ok[m]) - auroc(rep[m], ok[m]); bs = []
        for _ in range(nb):
            ii = np.concatenate([G[f] for f in rng.choice(U, len(U))])
            bs.append(auroc(s[ii], ok[ii]) - auroc(rep[ii], ok[ii]))
        out[p] = (pt, np.array(bs))
    return out


def holm_lower(out):
    """one-sided Holm over P1-P3: k-th smallest p at alpha 0.025 / (3 - k); returns {P: (point, lower bound, pass)}"""
    ps = {p: float(np.mean(b <= 0)) for p, (_, b) in out.items()}; res = {}
    for k, p in enumerate(sorted(ps, key=ps.get)):
        a = 0.025 / (3 - k); lo = float(np.nanquantile(out[p][1], a))
        res[p] = (out[p][0], lo, lo > 0)
    return res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--res', default=os.path.join(REPO, 'results')); ap.add_argument('--K', type=int, default=100)
    ap.add_argument('--micro', action='store_true'); ap.add_argument('--smoke', action='store_true'); ap.add_argument('--selftest', action='store_true'); ap.add_argument('runs', nargs='*')
    a = ap.parse_args(); rng = np.random.default_rng(0)
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    T, cov = load(a.res, a.runs, a.K, a.micro)
    e1, e2 = 28 * a.K / 100, 49 * a.K / 100
    sets = {'all': T, 'bin1': [t for t in T if t[4] < e1], 'bin2': [t for t in T if e1 <= t[4] < e2]}
    rep = {}
    for k, S in sets.items():
        nf = sum(not t[2] for t in S)
        rep[k] = dict(n=len(S), fails=nf, res=holm_lower(contrast(S, None, rng, 200 if a.smoke else 2000)) if nf and nf < len(S) else None)
    print('coverage', json.dumps(cov), '| scored %d' % len(T))
    for rid, c in cov['per_run'].items():
        print('no-pose drop %s: %d of %d flat (%.1f %%)' % (rid, c['no_pose'], c['n_flat'], 100 * c['no_pose'] / max(c['n_flat'], 1)))
    if len({picker_of(r) for r in a.runs}) >= 2:
        R = rules14(T, rng, 200 if a.smoke else 2000)
        if a.smoke:
            print('rules 1-4: computed, %d cells, all flags boolean %s' % (sum(len(v) for v in R.values()), all(isinstance(x['ok'], bool) for v in R.values() for x in v.values())))
        else:
            for r, v in R.items():
                print('rule %d: ' % r + ' | '.join('%s %s %s' % (k, json.dumps({a_: (round(b_, 4) if isinstance(b_, float) else b_) for a_, b_ in x.items() if a_ != 'ok'}), 'PASS' if x['ok'] else 'no') for k, x in v.items()))
            if rep['all']['res']:
                print('verdict (rules 1-5, before the bin control and the K400 leg):', verdict(R, rep['all']['res']))
    for k, v in rep.items():
        if a.smoke:
            fin = v['res'] is not None and all(np.isfinite(x[0]) and np.isfinite(x[1]) for x in v['res'].values())
            print('%s: n %d, both classes %s, all numbers finite %s' % (k, v['n'], v['res'] is not None, fin))
        else:
            print('%s: n %d fails %d | ' % (k, v['n'], v['fails']) + ' | '.join(
                '%s %+.4f lo %+.4f %s' % (p, *x[:2], 'PASS' if x[2] else 'no') for p, x in (v['res'] or {}).items()))


if __name__ == '__main__':
    main()

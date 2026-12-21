"""SUB1 candidate 14 real-row scorer, rule 5 + n_inl-bin control (engineer 2026-12-21, T95; prereg results/sub1/cand14_realrow_prereg_2026-12-19.json
+ cand14_bins_addendum_2026-12-20.md). Rules 1-4 of the 11 Dec prereg are not in here yet.

  python tools/sub1_cand14_score.py --res RESULTS_DIR [--K 100] [--micro] [--smoke] RUN_ID [RUN_ID ...]

Rows must come from kpbench.run --save-picks --save-inliers. Per flat query (plane_frac >= 0.85): fail = kpbench.stats rule
(no pose, > 25 cm or > 2 deg); predictors from the centre Schur block S of H = sum over inliers J^T J (sub1_cand14_dryrun.hess):
P1 = lambda_min(S), P2 = P1 / n_inl, P3 = lambda_min(S) / lambda_max(S); comparator rep5 (row column 8).
No-pose queries are dropped from every AUROC (primary rule). AUROC = P(score of a success > score of a fail).
Rule 5: AUROC(P) - AUROC(rep5) on the same queries, flight bootstrap (resample flights), Holm over P1-P3, one-sided lower bound > 0.
Bin control: same contrast inside n_inl bins 1-2 (edges 28 / 49 at K100, x K/100 otherwise); gain must survive in at least one.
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
    cov = dict(n_flat=0, no_pose=0, no_field=0, lt4=0)
    for rid in rids:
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
                cov['n_flat'] += 1
                op = (J.get('onplane') or {}).get(str(q)); pk = (J.get('picks') or {}).get(str(q))
                if op is None or len(op) < 6 or pk is None:
                    cov['no_field'] += 1; continue
                if op[5] is None or r[2] is None:
                    cov['no_pose'] += 1; continue                           # dropped from every AUROC (primary)
                ok = [i for i in op[5] if op[4][i] is not None]
                if len(ok) < 4:
                    cov['lt4'] += 1; continue
                P = np.array([pk[i] for i in ok], float); z = np.array([op[4][i] for i in ok], float)
                X = np.stack([(P[:, 0] - CX) * z / FX, (P[:, 1] - CY) * z / FY, z], 1)
                ev = schur(X); fail = r[2] > 25 or r[3] > 2
                T.append((rid, fl, not fail, r[8], len(op[5]), ev[0], ev[0] / len(op[5]), ev[0] / ev[-1]))
    return T, cov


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
    ap.add_argument('--micro', action='store_true'); ap.add_argument('--smoke', action='store_true'); ap.add_argument('runs', nargs='+')
    a = ap.parse_args(); rng = np.random.default_rng(0)
    T, cov = load(a.res, a.runs, a.K, a.micro)
    e1, e2 = 28 * a.K / 100, 49 * a.K / 100
    sets = {'all': T, 'bin1': [t for t in T if t[4] < e1], 'bin2': [t for t in T if e1 <= t[4] < e2]}
    rep = {}
    for k, S in sets.items():
        nf = sum(not t[2] for t in S)
        rep[k] = dict(n=len(S), fails=nf, res=holm_lower(contrast(S, None, rng, 200 if a.smoke else 2000)) if nf and nf < len(S) else None)
    print('coverage', json.dumps(cov), '| scored %d' % len(T))
    for k, v in rep.items():
        if a.smoke:
            fin = v['res'] is not None and all(np.isfinite(x[0]) and np.isfinite(x[1]) for x in v['res'].values())
            print('%s: n %d, both classes %s, all numbers finite %s' % (k, v['n'], v['res'] is not None, fin))
        else:
            print('%s: n %d fails %d | ' % (k, v['n'], v['fails']) + ' | '.join(
                '%s %+.4f lo %+.4f %s' % (p, *x[:2], 'PASS' if x[2] else 'no') for p, x in (v['res'] or {}).items()))


if __name__ == '__main__':
    main()

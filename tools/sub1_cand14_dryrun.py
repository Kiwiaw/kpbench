"""SUB1 candidate 14 dry-run (engineer 2026-12-17): coverage of B_raw / B_inl on rows written by --save-picks --save-inliers.

  python tools/sub1_cand14_dryrun.py --res RESULTS_DIR RUN_ID [RUN_ID ...] [--micro]
  python tools/sub1_cand14_dryrun.py --res results --ninl-only raco_dpp0.5_K100_same_lg ...   (board rows without picks)

Metric = keypoint-gap-agent tools/sub1_ab_selftest.py metric_b: H = sum over PnP inliers of J_i^T J_i (px, pose = so(3) rad +
camera centre m), rotation marginalised S = H_cc - H_cr H_rr^-1 H_rc; B_raw = lambda_min(S), B_inl = B_raw / n_inl.
Inlier 3D = to3d(stored pick u, v, stored per-pick depth) in the query camera frame, i.e. H at the TRUE pose: the rows do not
store the estimated pose (bench.pnp full=True keeps R, t only in the worker). Also checks lambda_min of the full 6x6 H.
Prints coverage counts only (no B values, no picker contrast, no AUROC: prereg frozen).
"""
import argparse, gzip, json, os, sys
import numpy as np
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, REPO)
from kpbench.data import FX, FY, CX, CY   # noqa: E402


def hess(X):
    """camera-frame inlier points (n, 3) -> (lambda_min of the centre Schur block, lambda_min of the full 6x6 J^T J)"""
    x, y, z = X.T
    dpu = np.stack([FX / z, 0 * z, -FX * x / z ** 2], 1); dpv = np.stack([0 * z, FY / z, -FY * y / z ** 2], 1)
    J = np.concatenate([np.concatenate([np.cross(X, dpu), -dpu], 1), np.concatenate([np.cross(X, dpv), -dpv], 1)])
    H = J.T @ J
    try:
        S = H[3:, 3:] - H[3:, :3] @ np.linalg.solve(H[:3, :3], H[3:, :3].T)
        ls = float(np.linalg.eigvalsh(S)[0])
    except np.linalg.LinAlgError:
        ls = np.nan
    return ls, float(np.linalg.eigvalsh(H)[0])


def query_status(row, op, picks):
    """-> (status, n_inl used); status in finite / no_field / no_pose / inl_lt4 / nonfinite / nonpos"""
    if op is None or len(op) < 6 or picks is None:
        return 'no_field', 0
    inl = op[5]
    if inl is None:
        return 'no_pose', 0                         # prereg: PnP failed (< 6 inliers) -> B = 0, stays in
    dep = op[4]; ok = [i for i in inl if dep[i] is not None]
    if len(ok) < 4:
        return 'inl_lt4', len(ok)
    P = np.array([picks[i] for i in ok], float); z = np.array([dep[i] for i in ok], float)
    X = np.stack([(P[:, 0] - CX) * z / FX, (P[:, 1] - CY) * z / FY, z], 1)
    ls, lf = hess(X); b_raw, b_inl = ls, ls / len(inl)
    if not (np.isfinite(b_raw) and np.isfinite(b_inl) and np.isfinite(lf)):
        return 'nonfinite', len(ok)
    return ('finite' if b_raw > 0 else 'nonpos'), len(ok)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--res', default=os.path.join(REPO, 'results'))
    ap.add_argument('--micro', action='store_true'); ap.add_argument('--ninl-only', action='store_true'); ap.add_argument('runs', nargs='+')
    a = ap.parse_args()
    micro = json.load(open(os.path.join(REPO, 'splits.json')))['micro'] if a.micro else None
    for rid in a.runs:
        d = os.path.join(a.res, 'runs', rid); C = {}; extra = dict(ninl_mismatch=0, depth_dropped=0, n=0)
        for fn in sorted(f for f in os.listdir(d) if f.endswith('.json.gz')):
            J = json.load(gzip.open(os.path.join(d, fn), 'rt')); fl = J['flight']
            keep = set(micro.get(fl, [])) if micro is not None else None
            for r in J['rows']:
                q = r[1]
                if keep is not None and q not in keep:
                    continue
                extra['n'] += 1
                if a.ninl_only:
                    k = 'n_inl None' if r[6] is None else ('n_inl < 4' if r[6] < 4 else ('n_inl 4-5' if r[6] < 6 else 'n_inl >= 6'))
                    C[k] = C.get(k, 0) + 1; continue
                op = (J.get('onplane') or {}).get(str(q)); pk = (J.get('picks') or {}).get(str(q))
                st, m = query_status(r, op, pk); C[st] = C.get(st, 0) + 1
                if st not in ('no_field', 'no_pose'):
                    extra['ninl_mismatch'] += len(op[5]) != r[6]; extra['depth_dropped'] += m < len(op[5])
        n = extra['n']; bad = n - C.get('finite', 0) - C.get('no_pose', 0)
        print('%s: %d queries | ' % (rid, n) + ', '.join('%s %d' % kv for kv in sorted(C.items())) +
              ('' if a.ninl_only else ' | len(inliers) != row n_inl %d, queries with an inlier lacking depth %d | cannot produce B_inl (not finite, not rule-0) %d = %.2f %%'
               % (extra['ninl_mismatch'], extra['depth_dropped'], bad, 100 * bad / max(n, 1))))


if __name__ == '__main__':
    main()

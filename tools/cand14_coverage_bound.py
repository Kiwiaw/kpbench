"""T95 addendum 2: UPPER BOUND on candidate-14 coverage from the saved MICRO rows, per map setting (results/main/kill_lines_2026-12-26.md).
    python tools/cand14_coverage_bound.py
The saved kpbench.evaluate rows hold no picks and no inlier index lists, so the metric's defined / undefined flag cannot be computed.
What the rows do give: a frame with no pose or with n_inl < 4 is certainly undefined. Counts only; no metric value exists here.
Toy: 393 frames, 20 without pose, 5 more with 3 inliers -> at most 368 defined (93.6 %)."""
import os, sys, json, gzip
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.cache import REPO
from kpbench.stats import fail_flags

if __name__ == '__main__':
    out = {}
    for m in ('ret10', 'past4'):
        o = {}; ok_all = None
        for p in ('grid', 'sd', 'dpp0.5', 'cube0.5'):
            fn = os.path.join(REPO, 'results', 'eval', 'micro', 'raco_%s_K100_lg_%s.json.gz' % (p, m))
            if not os.path.exists(fn):
                continue
            J = json.load(gzip.open(fn, 'rt')); R = J['rows']; f = fail_flags(R)
            und = [r[2] is None or r[6] < 4 for r in R]; ok = {(r[0], r[1]) for r, u in zip(R, und) if not u}
            o[p] = dict(rows=len(R), certainly_undefined=sum(und), no_pose=sum(r[2] is None for r in R),
                        undefined_and_pose_fail=int(sum(u and x for u, x in zip(und, f))), undefined_and_pose_ok=int(sum(u and not x for u, x in zip(und, f))),
                        possibly_defined_and_pose_fail=int(sum((not u) and x for u, x in zip(und, f))),
                        possibly_defined_and_pose_ok=int(sum((not u) and (not x) for u, x in zip(und, f))),
                        onplane_fields=len(next(iter(next(iter(J['onplane'].values())).values()))), has_picks='picks' in J)
            ok_all = ok if ok_all is None else ok_all & ok
        o['all_pickers_possibly_defined'] = len(ok_all); o['share_upper_bound'] = round(len(ok_all) / 393, 4)
        out[m] = o
    json.dump(out, open(os.path.join(REPO, 'results', 'sub1', 'cand14_coverage_bound_2026-12-26.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))

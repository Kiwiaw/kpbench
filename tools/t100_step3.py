"""T100 step 3 (b), (c): score-power quality for dpp0.5 (results/sub3/score_power_prereg_2026-12-28.md).
    python tools/t100_step3.py counts     -> evaluability counts on the 393 MICRO query frames (no pose result read)
    python tools/t100_step3.py arms       -> g 1.836, g 0.918 and control C in ret10 and past4 (6 runs, picks saved)
Output results/sub3/score_power_micro_2026-12-28.json (the two calls fill their own keys).
Toy: a frame with 2000 candidates, 1500 with depth, 900 of them with score > 0 -> positive pool 900 (>= 200 = evaluable)."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import Flight, DEPTH_MAX
from kpbench.cache import Cands, REPO
from kpbench.splits import load
from kpbench.pickers import parse
from kpbench import scorepow

OUT = os.path.join(REPO, 'results', 'sub3', 'score_power_micro_2026-12-28.json')
ARMS = ['dppsp0.5g1.836', 'dppsp0.5g0.918', 'dppsp0.5c']


def pick_stats(names):
    """per picker on the 393 query frames: mean pick rank, share of picks with score <= 0, floor / rank-form counters"""
    res = {}
    for name in names:
        pk = parse(name); rk = []; neg = []; npos = []; rankform = 0
        scorepow.STATS.update(frames=0, rankform=0, at_floor=0, npos=[])
        for fid, qs in load()['micro'].items():
            F = Flight(fid); C = Cands(F.slug, 'raco')
            for q in qs:
                u, v, s, z, de = C.frame(q); st = scorepow.scores(F, q, len(u)); ok = z < DEPTH_MAX
                i = pk(u, v, s, z, 100, ctx=(F, C, q)) if getattr(pk, 'needs_past', False) else pk(u, v, s, z, 100)
                rk.append(float(np.mean(i))); neg.append(float((st[i] <= 0).mean())); npos.append(int((ok & (st > 0)).sum()))
                rankform += bool(ok.any() and st[ok].max() <= 0)
        res[name] = dict(mean_pick_rank=round(float(np.mean(rk)), 1), picks_nonpositive_share=round(float(np.mean(neg)), 4),
                         frames_with_nonpositive_pick=int(np.sum(np.array(neg) > 0)), at_floor=int(scorepow.STATS['at_floor']))
        common = dict(frames=len(rk), positive_pool_median=float(np.median(npos)), positive_pool_min=int(np.min(npos)),
                      positive_pool_p10=float(np.percentile(npos, 10)), frames_max_score_nonpositive=int(rankform))
    return res, common


if __name__ == '__main__':
    J = json.load(open(OUT)) if os.path.exists(OUT) else {}
    if sys.argv[1] == 'counts':
        res, common = pick_stats(['dpp0.5'])
        J['counts'] = dict(common, raw_dpp05=res['dpp0.5'], evaluable=bool(common['positive_pool_median'] >= 200 and common['frames_max_score_nonpositive'] <= 4))
    else:
        from kpbench.evaluate import evaluate
        res, _ = pick_stats(ARMS + ['dpp0.5']); J['arms'] = {}
        for name in ARMS:
            J['arms'][name] = dict(res[name])
            for m in ('ret10', 'past4'):
                out, rows, flat = evaluate(name, mapmode=m, save=True, save_picks=True)
                J['arms'][name][m] = dict(flat_fails=int(round(out['fail_flat'] * out['n_flat'] / 100)), rep5=out['rep5'], secs=out['secs'])
        J['arms']['dpp0.5 (raw, stored)'] = dict(res['dpp0.5'], ret10=dict(flat_fails=92), past4=dict(flat_fails=169), rep5=0.359)
    json.dump(J, open(OUT, 'w'), indent=1); print(json.dumps(J, indent=1))

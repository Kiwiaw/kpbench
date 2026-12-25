"""T99 smoke of the map modes (results/main/map_settings_2026-12-25.md): structure checks, then pickers x modes on MICRO.
    python tools/past4_smoke.py [picker ...]        (default grid sd dpp0.5; K100, LightGlue; rows saved to results/eval/micro)
Prints flat fails of 393 per picker and mode. Smoke, 2 flights: no verdict."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import Flight
from kpbench.cache import Cands, REPO
from kpbench.mapmodes import near_fn
from kpbench.evaluate import evaluate, query_sets

MODES = ('same', 'ret10', 'past4')


def structure():
    """past4: no keyframe at or after the query, <= 4, newest = floor(q / 10) * 10; ret10: exactly 10 distinct keyframes"""
    out = {}
    for fid, qs in query_sets('micro').items():
        F = Flight(fid); C = Cands(F.slug, 'raco'); p4 = near_fn(F, C, 'past4'); r10 = near_fn(F, C, 'ret10'); sm = near_fn(F, C, 'same')
        a = [p4(q) for q in qs]; b = [r10(q) for q in qs]; s = [sm(q) for q in qs]
        out[fid] = dict(queries=len(qs), past4_future=sum(any(k >= q for k in n) for q, n in zip(qs, a)),
                        past4_not4=sum(len(n) != 4 for n in a), past4_newest_ok=sum(n[0] == q // 10 * 10 for q, n in zip(qs, a)),
                        ret10_not10=sum(len(set(n)) != 10 for n in b), ret10_with_future=sum(any(k > q for k in n) for q, n in zip(qs, b)),
                        ret10_shares_same=round(sum(len(set(x) & set(y)) for x, y in zip(b, s)) / sum(len(y) for y in s), 3),
                        same_with_future=sum(any(k > q for k in n) for q, n in zip(qs, s)))
    return out


if __name__ == '__main__':
    pickers = sys.argv[1:] or ['grid', 'sd', 'dpp0.5']
    res = dict(structure=structure(), runs=[]); print(json.dumps(res['structure']), flush=True)
    for p in pickers:
        for m in MODES:
            o, rows, flat = evaluate(p, 'micro', 100, 'raco', 'lg', save=True, mapmode=m)
            o['flat_fails'] = int(round(o['fail_flat'] * o['n_flat'] / 100)); res['runs'].append(o)
            print(p, m, 'flat fails %d of %d, rep5 %.4f, %.0f s' % (o['flat_fails'], o['n_flat'], o['rep5'], o['secs']), flush=True)
    fn = os.path.join(REPO, 'results', 'main', 'past4_smoke_2026-12-25.json'); json.dump(res, open(fn, 'w'), indent=1)

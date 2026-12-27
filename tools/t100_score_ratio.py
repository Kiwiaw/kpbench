"""T100 step 2 (a): true RaCo ranker scores on the MICRO query frames (the laptop cache holds rank only, s = -rank).
    python tools/t100_score_ratio.py        -> results/sub3/score_ratio_micro_2026-12-27.json
Per frame: run RaCo, check its strongest candidates are the cached ones in the cached order (pixel distance < 0.5 px on the first 300),
then ratio = s(rank 100) / s(max) over the candidates with depth. g solves (median ratio)^g = 0.37 (the rank form's quality at rank 100).
Toy: scores 0.9 (max) and 0.6 at rank 100 -> ratio 0.67 -> g = ln 0.37 / ln 0.67 = 2.5. No pose result is read."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import Flight, DEPTH_MAX, W, H
from kpbench.cache import Cands, REPO
from kpbench.splits import load
from kpbench.extract import load_models

if __name__ == '__main__':
    _, _, det = load_models({'raco'}); R = []; bad = 0; neg = 0; smin = []; smax = []
    for fid, qs in load()['micro'].items():
        F = Flight(fid); C = Cands(F.slug, 'raco')
        for q in qs:
            u, v, s, z, de = C.frame(q); kp, sc = det(F.img(q), 'raco'); n = min(300, len(u), len(kp))
            d = np.hypot(np.clip(kp[:n, 0], 0, W - 1) - u[:n], np.clip(kp[:n, 1], 0, H - 1) - v[:n])
            if len(kp) != len(u) or (d < 0.5).mean() < 0.99:
                bad += 1; continue
            ok = np.flatnonzero(z < DEPTH_MAX); so = sc[ok].astype(float)
            if len(so) <= 100:
                continue
            neg += so.min() <= 0; smin.append(float(so.min())); smax.append(float(so.max())); R.append(float(so[100] / so.max()))
    R = np.array(R); m = float(np.median(R)) if len(R) else None
    out = dict(frames=393, order_check_failed=bad, scored=len(R), frames_with_nonpositive_score=int(neg),
               score_max_median=round(float(np.median(smax)), 4) if smax else None, score_min_median=round(float(np.median(smin)), 4) if smin else None,
               ratio_median=None if m is None else round(m, 4), ratio_p10=round(float(np.percentile(R, 10)), 4) if len(R) else None,
               ratio_p90=round(float(np.percentile(R, 90)), 4) if len(R) else None,
               g=round(float(np.log(0.37) / np.log(m)), 3) if m and 0 < m < 1 else None)
    json.dump(out, open(os.path.join(REPO, 'results', 'sub3', 'score_ratio_micro_2026-12-27.json'), 'w'), indent=1); print(json.dumps(out))

"""T100 step 3 (a): true RaCo ranker scores for every frame of the MICRO flights, as a side file next to the candidate cache.
    python tools/t100_scores.py      -> <CACHE_DIR>/<slug>_raco_scores.npz  (s (N, C) float32, ok (N,) bool); prints counts only
ok[f] = RaCo returns the cached number of candidates and >= 99 % of the first 300 lie within 0.5 px of the cached ones in the
cached order (the check of tools/t100_score_ratio.py), and the scores are non-increasing. The candidate cache is not written."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.data import Flight, W, H
from kpbench.cache import Cands, CACHE_DIR, NCAND
from kpbench.splits import load
from kpbench.extract import load_models

if __name__ == '__main__':
    _, _, det = load_models({'raco'}); out = {}
    for fid in load()['micro']:
        F = Flight(fid); C = Cands(F.slug, 'raco'); S = np.full((F.N, NCAND), np.nan, np.float32); ok = np.zeros(F.N, bool)
        for f in range(F.N):
            u, v, s, z, de = C.frame(f); kp, sc = det(F.img(f), 'raco'); n = min(300, len(u), len(kp))
            d = np.hypot(np.clip(kp[:n, 0], 0, W - 1) - u[:n], np.clip(kp[:n, 1], 0, H - 1) - v[:n])
            ok[f] = len(kp) == len(u) and (d < 0.5).mean() >= 0.99 and bool((np.diff(sc) <= 0).all())
            S[f, :min(len(sc), NCAND)] = sc[:NCAND]
        np.savez(os.path.join(CACHE_DIR, F.slug + '_raco_scores.npz'), s=S, ok=ok)
        out[fid] = dict(frames=int(F.N), ok=int(ok.sum()))
    print(json.dumps(out))

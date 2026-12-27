"""27 Dec MICRO arms (results/main/kill_lines_2026-12-27.md): past8 map (MAIN, T99), save-picks re-runs (SUB1, T95), capped SSC (SUB4, T75), sd old map (SUB2, T97).
    python tools/t99_session_2026-12-27.py [main|sub1|sub4|sub2 ...]    (K100, LightGlue; rows to results/eval/micro; summary appended to results/main/micro_arms_2026-12-27.json)
Mean pick rank = mean position of the picks in the score-ordered candidate list (0 = strongest). Toy: picks at ranks 0, 40, 215 -> 85."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.cache import REPO
from kpbench.pickers import parse
from kpbench.evaluate import evaluate
from t99_micro_arms import ranked

ARMS = {'main': [(p, 'past8', False) for p in ('dpp0.5', 'grid', 'sd')],
        'sub1': [(p, m, True) for m in ('past4', 'ret10') for p in ('grid', 'sd', 'dpp0.5', 'cube0.5')],
        'sub4': [(p, m, False) for m in ('past4', 'ret10') for p in ('ssc1p300', 'ssc1p500')],
        'sub2': [('sd', 'same', False)]}

if __name__ == '__main__':
    fn = os.path.join(REPO, 'results', 'main', 'micro_arms_2026-12-27.json')
    for lane in sys.argv[1:] or list(ARMS):
        for name, m, picks in ARMS[lane]:
            pk = ranked(parse(name))
            o, _, _ = evaluate(pk, 'micro', 100, 'raco', 'lg', save=True, name=name, mapmode=m, save_picks=picks, save_inliers=picks)
            o['flat_fails'] = int(round(o['fail_flat'] * o['n_flat'] / 100)); o['mean_pick_rank'] = round(pk.rank / pk.n, 1); o['lane'] = lane
            print(json.dumps(o), flush=True)
            old = json.load(open(fn)) if os.path.exists(fn) else []
            json.dump(old + [o], open(fn, 'w'), indent=1)

"""T95 addendum 5: coverage of the candidate-14 metric across pickers on hospital/P041 (results/sub1/cand14_coverage_rule_2026-12-25.md).
    python tools/cand14_coverage.py <results folder with runs/raco_<picker>_K100_same_lg_inl> [picker ...]
Prints ONLY counts (frames scored per picker, under all, unscored split flat / not flat). No metric value is printed or stored."""
import os, sys, json, gzip
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench.cache import REPO
from seed_retest import logp, FL

if __name__ == '__main__':
    res = sys.argv[1]; pickers = sys.argv[2:] or ['grid', 'sd', 'dpp0.5']
    lab = json.load(open(os.path.join(REPO, 'results', 'labels', FL + '.json')))
    out = dict(flight=FL, map='same', K=100, seed=0, per_picker={})
    S, Q = {}, None
    for p in pickers:
        J = json.load(gzip.open(os.path.join(res, 'runs', 'raco_%s_K100_same_lg_inl' % p, FL + '.json.gz'), 'rt'))
        qs = [r[1] for r in J['rows']]; Q = qs if Q is None else Q
        assert qs == Q, 'query lists differ'
        S[p] = set(logp(J)); flat = {q for q in qs if (lab[str(q)].get('plane_frac') or 0) >= 0.85}
        un = set(qs) - S[p]
        out['per_picker'][p] = dict(rows=len(qs), scored=len(S[p]), share=round(len(S[p]) / len(qs), 4), unscored_flat=len(un & flat), unscored_not_flat=len(un - flat))
    al = set.intersection(*S.values()); un = set(Q) - al
    out['all_pickers'] = dict(scored=len(al), share=round(len(al) / len(Q), 4), unscored_flat=len(un & flat), unscored_not_flat=len(un - flat), flat_frames=len(flat))
    out['kill'] = dict(any_picker_below_90=any(v['share'] < 0.9 for v in out['per_picker'].values()), all_three_below_85=out['all_pickers']['share'] < 0.85)
    print(json.dumps(out, indent=1))

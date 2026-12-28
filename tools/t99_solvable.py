"""T99 step 4: are the rule-invariant fails solvable? (results/main/kill_lines_2026-12-28.md, MAIN block)
    python tools/t99_solvable.py     -> results/main/solvable_2026-12-28.json
Reads the --save-gt rows of dpp0.5 and grid (files ending _pg) and the 26 Dec rows of grid, sd, dpp0.5, cube0.5.
A frame is solvable if >= 12 of its matches under dpp0.5 agree with the TRUE pose within 3 px (kpbench.evaluate.gt_consistent).
Groups of the all-four-fail frames: pose under every rule / no pose under every rule / mixed.
Toy: frame failed by all four rules, every rule returns a (wrong) pose, dpp0.5 has 40 matches of which 15 fit the true pose -> solvable."""
import os, sys, json, gzip
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.cache import REPO
from kpbench.stats import fail_flags

RULES = ['grid', 'sd', 'dpp0.5', 'cube0.5']; REF = {'ret10': {'dpp0.5': 92, 'grid': 123}, 'past4': {'dpp0.5': 169, 'grid': 187}}
GROUPS = {'ret10': [42, 2, 26], 'past4': [39, 24, 73]}; NEED = 12


def rows(p, m, tag=''):
    return json.load(gzip.open(os.path.join(REPO, 'results', 'eval', 'micro', 'raco_%s_K100_lg_%s%s.json.gz' % (p, m, tag)), 'rt'))


if __name__ == '__main__':
    out = {}
    for m in ('ret10', 'past4'):
        fail, pose = {}, {}
        for p in RULES:
            J = rows(p, m); f = fail_flags(J['rows'])
            fail[p] = {(r[0], r[1]) for r, x in zip(J['rows'], f) if x}; pose[p] = {(r[0], r[1]) for r in J['rows'] if r[2] is not None}
        al = set.intersection(*fail.values())
        g = {'pose_every_rule': {k for k in al if all(k in pose[p] for p in RULES)}, 'no_pose_every_rule': {k for k in al if not any(k in pose[p] for p in RULES)}}
        g['mixed'] = al - g['pose_every_rule'] - g['no_pose_every_rule']
        if [len(g[k]) for k in ('pose_every_rule', 'no_pose_every_rule', 'mixed')] != GROUPS[m]:
            raise RuntimeError('FREEZE: groups %s, stored %s' % ([len(v) for v in g.values()], GROUPS[m]))
        o = {'all_four_fail': len(al)}
        for p in ('dpp0.5', 'grid'):
            J = rows(p, m, '_pg'); f = fail_flags(J['rows']); nf = int(sum(f))
            if nf != REF[m][p]:
                raise RuntimeError('FREEZE: %s %s flat fails %d, stored %d' % (p, m, nf, REF[m][p]))
            if {(r[0], r[1]) for r, x in zip(J['rows'], f) if x} != fail[p]:
                raise RuntimeError('FREEZE: %s %s fail set differs from the 26 Dec rows' % (p, m))
            ngt = {(r[0], r[1]): len(J['onplane'][r[0]][str(r[1])][6]) for r in J['rows']}; nm = {(r[0], r[1]): r[5] for r in J['rows']}
            ok = [k for k in ngt if k not in fail[p]]
            c = dict(flat_fails=nf, pass_frames=dict(n=len(ok), solvable=sum(ngt[k] >= NEED for k in ok), median_gt_matches=float(np.median([ngt[k] for k in ok])),
                                                     median_matches=float(np.median([nm[k] for k in ok]))),
                     own_fails=dict(n=nf, solvable=sum(ngt[k] >= NEED for k in fail[p])))
            for name, S in g.items():
                v = np.array([ngt[k] for k in S]); c[name] = dict(n=len(S), solvable=int((v >= NEED).sum()), ge6=int((v >= 6).sum()), zero=int((v == 0).sum()),
                                                                  median_gt_matches=float(np.median(v)) if len(v) else None,
                                                                  median_matches=float(np.median([nm[k] for k in S])) if len(S) else None)
            o[p] = c
        out[m] = o
    n = out['ret10']['dpp0.5']['pose_every_rule']['solvable']
    out['kill'] = 'MET: matching floor (%d of 42 < 11)' % n if n < 11 else 'T27 next: %d of 42 >= 21' % n if n >= 21 else 'mixed: %d of 42' % n
    json.dump(out, open(os.path.join(REPO, 'results', 'main', 'solvable_2026-12-28.json'), 'w'), indent=1); print(json.dumps(out, indent=1))

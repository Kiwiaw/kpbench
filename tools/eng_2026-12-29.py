"""29 Dec 2026 engineer session, MICRO (393 flat, screening). Rules: results/main/kill_lines_2026-12-29.md (committed first).
    python tools/eng_2026-12-29.py unlimk [ret10|past4]   T97 objection 27: the all-rule fails with every cached candidate (no selection)
    python tools/eng_2026-12-29.py pool [ret10|past4]     T75 objection 26: grid / dpp0.5 from the P strongest candidates with depth
    python tools/eng_2026-12-29.py reseed                 objection 24: PnP seeds 0-3 on the 70 ret10 all-rule fails, four rules
    python tools/eng_2026-12-29.py sweep                  objection 25: fail counts at 9 pose thresholds, stored rows
    python tools/eng_2026-12-29.py onplane                SUB3: on-plane share of the picks, dpp0.5 - cube0.5, stored save-picks rows
Each mode writes results/<lane>/<name>_2026-12-29.json. Rows of new runs go to results/eval/micro.
Toy (pool): frame with 1500 candidates with depth, P = 300 -> the rule only sees the 300 strongest of them."""
import os, sys, json, gzip, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.cache import REPO
from kpbench.data import DEPTH_MAX
from kpbench.stats import fail_flags, block_ids
from kpbench.splits import load as load_splits
from kpbench import bench
from kpbench.pickers import parse, fill, grid_cells
from kpbench.evaluate import evaluate, eval_flight

RULES = ['grid', 'sd', 'dpp0.5', 'cube0.5']; GROUPS = {'ret10': [42, 2, 26], 'past4': [39, 24, 73]}; NEED = 12
EV = os.path.join(REPO, 'results', 'eval', 'micro'); DAY = '2026-12-29'


def load(p, m, tag='', K=100):
    return json.load(gzip.open(os.path.join(EV, 'raco_%s_K%d_lg_%s%s.json.gz' % (p, K, m, tag)), 'rt'))


def fails_of(J, **kw):
    return {(r[0], r[1]) for r, x in zip(J['rows'], fail_flags(J['rows'], **kw)) if x}


def allfail_groups(m):
    """-> {group: set of (flight, q)} of the frames failed by all four rules at K100; raises unless the stored group sizes reproduce"""
    fail, pose = {}, {}
    for p in RULES:
        J = load(p, m); fail[p] = fails_of(J); pose[p] = {(r[0], r[1]) for r in J['rows'] if r[2] is not None}
    al = set.intersection(*fail.values())
    g = {'pose_every_rule': {k for k in al if all(k in pose[p] for p in RULES)}, 'no_pose_every_rule': {k for k in al if not any(k in pose[p] for p in RULES)}}
    g['mixed'] = al - g['pose_every_rule'] - g['no_pose_every_rule']
    if [len(g[k]) for k in ('pose_every_rule', 'no_pose_every_rule', 'mixed')] != GROUPS[m]:
        raise RuntimeError('FREEZE: groups %s, stored %s' % ([len(v) for v in g.values()], GROUPS[m]))
    return g


def memo(pk):
    """same frame -> same picks, computed once (the re-seed arms repeat the picking 4 times)"""
    def f(u, v, s, z, K):
        key = (len(u), u[:16].tobytes(), v[:16].tobytes(), K)
        if key not in f.c: f.c[key] = pk(u, v, s, z, K)
        return f.c[key]
    f.c = {}
    return f


def run_subset(pk, name, K, m, frames, tag, gt=True):
    """evaluate only the given (flight, q) frames; map = every keyframe the map mode needs, picked by the same rule. -> saved J"""
    rows, flat, plane = [], [], {}
    for fid in load_splits()['micro']:
        qs = sorted(q for f, q in frames if f == fid)
        if not qs: continue
        r, fl, pl, _ = eval_flight(fid, qs, pk, K, 'raco', 'lg', False, mapmode=m, save_picks=gt, save_inliers=gt, save_gt=gt)
        rows += r; flat += fl; plane[fid] = pl
    if gt:                                                    # keep only [on-plane share, picks with depth, fit share, n inliers, n true-pose matches]: 2000 picks per frame are not stored
        plane = {f: {q: e[:3] + [None if e[5] is None else len(e[5]), len(e[6])] for q, e in d.items()} for f, d in plane.items()}
    J = dict(summary=dict(picker=name, K=K, map=m, n=len(rows), subset=tag, pnp_seed=bench.PNP_SEED), rows=rows, flat=[bool(x) for x in flat], onplane=plane)
    json.dump(J, gzip.open(os.path.join(EV, 'raco_%s_K%d_lg_%s_%s.json.gz' % (name, K, m, tag)), 'wt'))
    return J


def unlimk(m):
    g = allfail_groups(m); frames = set.union(*g.values()); t0 = time.time()
    J = run_subset(lambda u, v, s, z, K: np.arange(min(K, len(u))), 'all', 2000, m, frames, 'allfail')   # every cached candidate (sd would drop the ones without depth and miss 'exactly K')
    f = fails_of(J); o = dict(map=m, frames=len(frames), secs=round(time.time() - t0, 1))
    ngt = {(r[0], r[1]): J['onplane'][r[0]][str(r[1])][4] for r in J['rows']}; nm = {(r[0], r[1]): r[5] for r in J['rows']}; ns = {(r[0], r[1]): r[4] for r in J['rows']}
    for name, S in g.items():
        o[name] = dict(n=len(S), passed=len(S - f), solvable=sum(ngt[k] >= NEED for k in S), zero_true=sum(ngt[k] == 0 for k in S),
                       median_matches=float(np.median([nm[k] for k in S])), median_true=float(np.median([ngt[k] for k in S])), median_picks=float(np.median([ns[k] for k in S])))
    o['passed'] = len(frames - f); o['solvable'] = sum(ngt[k] >= NEED for k in frames)
    if m == 'ret10':
        o['kill'] = ('MET: %d of 70 pass at unlimited K (> 12): floor is a K100 statement' if o['passed'] > 12 else 'not met: %d of 70 pass (<= 12): floor stands') % o['passed']
    return o


def pooled(rule, P):
    """the rule on the P strongest candidates with depth only (ssc1p<P>'s pool); fill by rank"""
    inner = None if rule == 'grid' else parse(rule)
    def f(u, v, s, z, K):
        ok = np.flatnonzero(z < DEPTH_MAX)[:P]
        if not len(ok):
            return np.arange(min(K, len(u)))
        if inner is None:                                     # pickers.pick_grid with the pool cut at P instead of pool_of (400)
            return fill(ok[grid_cells(np.stack([u[ok], v[ok]], 1), K)], len(u), K)
        return fill(ok[np.asarray(inner(u[ok], v[ok], s[ok], z[ok], K), int)], len(u), K)
    return f


def pool(m):
    ref = {'ret10': 123, 'past4': 187}[m]; out = dict(map=m, arms={})
    for rule, P in [('grid', 400), ('grid', 300), ('grid', 500), ('grid', 2000), ('dpp0.5', 300), ('dpp0.5', 500)]:
        name = 'pool%d+%s' % (P, rule)
        o, rows, _ = evaluate(pooled(rule, P), 'micro', 100, 'raco', 'lg', save=True, name=name, mapmode=m)
        n = int(sum(fail_flags(rows))); out['arms'][name] = dict(flat_fails=n, rep5=o['rep5'], secs=o['secs']); print(name, m, n, o['rep5'], o['secs'], flush=True)
        if (rule, P) == ('grid', 400) and n != ref:
            raise RuntimeError('FREEZE: grid at pool 400 = %d, stored grid %d' % (n, ref))
    ssc = {300: 'ssc1p300', 500: 'ssc1p500', 2000: 'ssc'}; out['grid_vs_ssc'] = {}
    for P, s in ssc.items():
        a = fails_of(load('pool%d+grid' % P, m)); b = fails_of(load(s, m))
        out['grid_vs_ssc'][str(P)] = dict(grid=len(a), ssc=len(b), only_grid=len(a - b), only_ssc=len(b - a))
    if m == 'ret10':
        n = out['arms']['pool300+grid']['flat_fails']
        out['kill'] = 'pool is the lever (%d >= 143)' % n if n >= 143 else 'rule is the lever (%d <= 127)' % n if n <= 127 else 'not separable on MICRO (%d in 128-142)' % n
    return out


def reseed():
    g = allfail_groups('ret10'); frames = set.union(*g.values()); out = dict(frames=len(frames), per={}); moved = set()
    pk = {p: memo(parse(p)) for p in RULES}
    for k in (0, 1, 2, 3):
        bench.PNP_SEED = k
        for p in RULES:
            J = run_subset(pk[p], p, 100, 'ret10', frames, 'allfail_s%d' % k, gt=False); ok = frames - fails_of(J)
            out['per']['%s s%d' % (p, k)] = len(ok); print(p, k, len(ok), flush=True)
            if k == 0 and ok:
                raise RuntimeError('FREEZE: %s seed 0 passes %d of the 70 all-fail frames' % (p, len(ok)))
            moved |= ok
    bench.PNP_SEED = 0
    out['moved'] = len(moved); out['moved_by_group'] = {n: len(S & moved) for n, S in g.items()}
    out['kill'] = ('MET: %d of 70 move (< 5): headline stands' if len(moved) < 5 else 'not met: %d of 70 move (>= 5): headline printed with the re-seed range') % len(moved)
    return out


THR = [(2, 5), (1, 10), (2, 10), (1, 25), (2, 25), (2, 50), (5, 25), (5, 50), (10, 500)]


def sweep():
    out = dict(thresholds=['%g deg / %g cm' % t for t in THR], breaks=[])
    for m in ('ret10', 'past4'):
        out[m] = {}
        for p in ('dpp0.5', 'cube0.5', 'grid', 'ssc', 'sd'):
            J = load(p, m); assert len(J['rows']) == 393
            out[m][p] = [int(sum(fail_flags(J['rows'], thr_cm=c, rot_deg=d))) for d, c in THR]
        for i, t in enumerate(THR):
            if not out[m]['dpp0.5'][i] < out[m]['grid'][i] < out[m]['sd'][i]:
                out['breaks'].append('%s %g deg / %g cm: dpp0.5 %d, grid %d, sd %d' % (m, t[0], t[1], out[m]['dpp0.5'][i], out[m]['grid'][i], out[m]['sd'][i]))
    out['kill'] = 'MET: order breaks at %d of 18 cells' % len(out['breaks']) if out['breaks'] else 'not met: dpp0.5 < grid < sd at 9 of 9 thresholds in both settings'
    return out


def onplane():
    out = {}
    for m in ('ret10', 'past4'):
        S = {}
        for p in RULES:
            J = load(p, m, '_p'); S[p] = {(r[0], r[1]): J['onplane'][r[0]][str(r[1])][0] for r in J['rows']}
        keys = sorted(k for k in S['dpp0.5'] if all(S[p][k] is not None for p in RULES))
        d = np.array([S['dpp0.5'][k] - S['cube0.5'][k] for k in keys]); _, inv = np.unique(block_ids([k[0] for k in keys], [k[1] for k in keys]), return_inverse=True)
        nb = inv.max() + 1; sd_ = np.bincount(inv, d, nb); c = np.bincount(inv, None, nb); pick = np.random.default_rng(0).integers(0, nb, (10000, nb))
        bs = sd_[pick].sum(1) / c[pick].sum(1)
        out[m] = dict(frames=len(keys), undefined=393 - len(keys), mean={p: round(float(np.mean([S[p][k] for k in keys])), 4) for p in RULES},
                      d_dpp_minus_cube=round(float(d.mean()), 4), ci95=[round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
                      dpp_higher=int((d > 0).sum()), cube_higher=int((d < 0).sum()), tied=int((d == 0).sum()),
                      per_flight={f: round(float(np.mean([x for x, k in zip(d, keys) if k[0] == f])), 4) for f in sorted({k[0] for k in keys})})
    out['same_in_both_maps'] = out['ret10']['d_dpp_minus_cube'] == out['past4']['d_dpp_minus_cube']
    x = out['ret10']['d_dpp_minus_cube']
    out['kill'] = ('MET: |%.4f| < 0.01: mechanism claim dropped' if abs(x) < 0.01 else 'not met: %+.4f, |d| >= 0.01') % x
    return out


if __name__ == '__main__':
    mode = sys.argv[1]; m = sys.argv[2] if len(sys.argv) > 2 else 'ret10'
    where = {'unlimk': ('audit', 't97_unlimitedK_micro_%s' % m), 'pool': ('main', 't75_pool_vs_rule_micro_%s' % m), 'reseed': ('main', 'e1_reseed_micro'),
             'sweep': ('main', 'e2_threshold_sweep_micro'), 'onplane': ('sub3', 'onplane_micro')}[mode]
    out = unlimk(m) if mode == 'unlimk' else pool(m) if mode == 'pool' else globals()[mode]()
    json.dump(out, open(os.path.join(REPO, 'results', where[0], '%s_%s.json' % (where[1], DAY)), 'w'), indent=1); print(json.dumps(out, indent=1))

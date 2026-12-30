"""30 Dec 2026 engineer session, MICRO (393 flat, screening). Rules: results/main/kill_lines_2026-12-30.md (committed first).
    python tools/eng_2026-12-30.py probe [ret10|past4]   MAIN: outlier-ratio probe on the all-rule fails at unlimited K
    python tools/eng_2026-12-30.py flatdef               SUB2: flat-definition sweep + all-rule-fail share, stored rows
    python tools/eng_2026-12-30.py obj23                 SUB2: flight-equal mean grid - dpp0.5 on the stored board rows
    python tools/eng_2026-12-30.py gtrows                SUB3: cube0.5 and sd rows with the true-match field (laptop GPU)
    python tools/eng_2026-12-30.py trueshare             SUB3: true-match share per rule, stored _pg rows
Toy (probe b): a frame returns 1700 matches, 25 of them true; keep the 100 most confident -> the solver sees 100, maybe 9 true."""
import os, sys, json, gzip, glob, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kpbench.cache import REPO, Cands
from kpbench.data import Flight, to3d, DEPTH_MAX, W, H
from kpbench.stats import fail_flags, block_ids
from kpbench.splits import load as load_splits
from kpbench import bench
from kpbench.evaluate import gt_consistent, evaluate
from kpbench.mapmodes import near_fn, needs_all
from kpbench.pickers import parse

RULES = ['grid', 'sd', 'dpp0.5', 'cube0.5']; GROUPS = {'ret10': [42, 2, 26], 'past4': [39, 24, 73]}
STORED = {'ret10': dict(passed=4, solvable=28), 'past4': dict(passed=6, solvable=31)}
EV = os.path.join(REPO, 'results', 'eval', 'micro'); DAY = '2026-12-30'; TOPN = (50, 100, 200)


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


def match_conf(uvq, dq, kfs):
    """bench.match_lightglue, but the confidence of each kept match is returned too -> (query idx, [(kf, point)], conf)"""
    import torch
    LG, dev = bench.lightglue(); best = {}
    with torch.no_grad():
        fq = dict(keypoints=torch.from_numpy(uvq.astype(np.float32))[None].to(dev), descriptors=torch.from_numpy(dq.astype(np.float32))[None].to(dev),
                  image_size=torch.tensor([[W, H]], dtype=torch.float32, device=dev))
        for ki, (uvk, dk) in enumerate(kfs):
            if len(uvk) < 2:
                continue
            fk = dict(keypoints=torch.from_numpy(uvk.astype(np.float32))[None].to(dev), descriptors=torch.from_numpy(dk.astype(np.float32))[None].to(dev),
                      image_size=torch.tensor([[W, H]], dtype=torch.float32, device=dev))
            out = LG({'image0': fq, 'image1': fk})
            m = out['matches'][0].cpu().numpy(); sc = out['scores'][0].cpu().numpy()
            for (a, b), s in zip(m, sc):
                if a not in best or s > best[a][0]:
                    best[a] = (float(s), ki, int(b))
    qi = np.array(sorted(best), int)
    return qi, [(best[a][1], best[a][2]) for a in qi], np.array([best[a][0] for a in qi])


def passes(obj, img, Rq, tq, seed=0):
    bench.PNP_SEED = seed
    try:
        err, rot, ninl = bench.pnp(obj, img, Rq, tq)
    finally:
        bench.PNP_SEED = 0
    return bool(err is not None and not (err > 25 or rot > 2))


def probe(m):
    g = allfail_groups(m); frames = set.union(*g.values()); t0 = time.time(); per = {}
    for fid in load_splits()['micro']:
        qs = sorted(q for f, q in frames if f == fid)
        if not qs: continue
        F = Flight(fid); C = Cands(F.slug, 'raco'); near_of = near_fn(F, C, m); near_q = {q: near_of(q) for q in qs}
        need = sorted({k for q in qs for k in near_q[q]} | (set(F.keyframes) if needs_all(m) else set())); MAP = {}
        for k in need:
            if k % 10 == 0:
                u, v, s, z, de = C.frame(k); i = np.flatnonzero(z < DEPTH_MAX); Rk, tk = F.cam_pose(k)
                MAP[k] = (to3d(u[i], v[i], z[i]) @ Rk.T + tk, de[i], np.stack([u[i], v[i]], 1))
        for q in qs:
            near = near_q[q]; Rq, tq = F.cam_pose(q); u, v, s, z, de = C.frame(q)
            mq, pairs, conf = match_conf(np.stack([u, v], 1), de, [(MAP[k][2], MAP[k][1]) for k in near])
            obj = np.array([MAP[near[ki]][0][pi] for ki, pi in pairs]).reshape(-1, 3); img = np.stack([u[mq], v[mq]], 1)
            gt = gt_consistent(obj, img, Rq, tq); isgt = np.zeros(len(mq), bool); isgt[gt] = True; order = np.argsort(-conf, kind='stable')
            e = dict(n=int(len(mq)), true=int(len(gt)), base=passes(obj, img, Rq, tq), oracle=passes(obj[gt], img[gt], Rq, tq) if len(gt) >= 6 else False,
                     gt_by_conf=''.join('1' if x else '0' for x in isgt[order]), conf=[round(float(x), 3) for x in conf[order]], top={})
            for N in TOPN:
                j = order[:N]; e['top'][str(N)] = [passes(obj[j], img[j], Rq, tq, k) for k in (0, 1, 2, 3)]
            per['%s:%d' % (fid, q)] = e
        print(fid, len(qs), round(time.time() - t0), flush=True)
    json.dump(dict(map=m, frames=per), gzip.open(os.path.join(EV, 'outlier_probe_%s.json.gz' % m), 'wt'))
    E = list(per.values()); n = len(E); o = dict(map=m, frames=n, secs=round(time.time() - t0, 1))
    o['base_passed'] = sum(e['base'] for e in E); o['solvable12'] = sum(e['true'] >= 12 for e in E)
    if o['base_passed'] != STORED[m]['passed'] or o['solvable12'] != STORED[m]['solvable']:
        raise RuntimeError('FREEZE: unlimited K %d pass / %d with >= 12 true, stored %s' % (o['base_passed'], o['solvable12'], STORED[m]))
    S = [e for e in E if e['true'] >= 12]
    o['a_oracle'] = dict(n=len(S), passed=sum(e['oracle'] for e in S), passed_base=sum(e['base'] for e in S),
                         all_frames_passed=sum(e['oracle'] for e in E), median_true=float(np.median([e['true'] for e in S])))
    o['b_top'] = {}
    for N in TOPN:
        c = [sum(e['top'][str(N)][k] for e in E) for k in (0, 1, 2, 3)]
        any13 = sum(any(e['top'][str(N)][1:]) for e in E); all13 = sum(all(e['top'][str(N)][1:]) for e in E)
        share = [e['gt_by_conf'][:N].count('1') / max(1, min(N, e['n'])) for e in E]
        o['b_top'][str(N)] = dict(seed0=c[0], seeds123=c[1:], cell=int(np.median(c[1:])), any_seed123=any13, every_seed123=all13,
                                  median_true_share=round(float(np.median(share)), 4), median_true_kept=float(np.median([e['gt_by_conf'][:N].count('1') for e in E])),
                                  frames_12_true_kept=sum(e['gt_by_conf'][:N].count('1') >= 12 for e in E))
    o['true_share_all'] = round(float(np.median([e['true'] / max(1, e['n']) for e in E])), 4)
    o['c_counts'] = {'>=6': sum(e['true'] >= 6 for e in E), '>=12': o['solvable12'], '>=20': sum(e['true'] >= 20 for e in E)}
    if m == 'ret10':
        a = o['a_oracle']['passed']; b = max(v['cell'] for v in o['b_top'].values())
        o['kill_a'] = ('MET: %d of 28 pass with only true matches (< 14): outlier-ratio limit not printed' if a < 14 else 'not met: %d of 28 pass with only true matches (>= 14)') % a
        o['kill_b'] = ('MET: best cell rescues %d of 70 (< 10): diagnosis only, no MAIN candidate' if b < 10 else 'not met: best cell rescues %d of 70 (>= 10): match-confidence filter re-dispatched') % b
    return o


FLATDEF = (0.85, 0.90, 0.95, 0.98); LOOSE = (0.55, 0.70, 0.80, 0.85)
THR = [(2, 5), (1, 10), (2, 10), (1, 25), (2, 25), (2, 50), (5, 25), (5, 50), (10, 500)]


def labels(fid):
    L = json.load(open(os.path.join(REPO, 'results', 'labels', fid.replace('/', '_') + '.json')))
    return {int(q): v.get('plane_frac') for q, v in L.items()}


def cell(fail, keys):
    """fail = {rule: set of failed keys}; keys = frames of the cell -> counts per rule, all-rule fails, share of dpp0.5's fails, order holds"""
    c = {p: len(fail[p] & keys) for p in RULES}; al = len(set.intersection(*fail.values()) & keys)
    return dict(n=len(keys), **c, all_rule=al, share=round(al / c['dpp0.5'], 3) if c['dpp0.5'] else None, judged=c['dpp0.5'] >= 20, order=c['dpp0.5'] < c['grid'] < c['sd'])


def board_rows(p, fid):
    J = json.load(gzip.open(os.path.join(REPO, 'results', 'runs', 'raco_%s_K100_same_lg' % p, fid.replace('/', '_') + '.json.gz'), 'rt'))
    return [[fid] + r[1:] for r in J['rows']]                 # stored column 0 is a flight index (T92), not the flight id


def flatdef():
    out = dict(strict={}, thresholds={}, loose_old_map={}); pf = {f: labels(f) for f in load_splits()['micro']}
    for m in ('ret10', 'past4'):
        J = {p: load(p, m) for p in RULES}; keys = {(r[0], r[1]) for r in J['grid']['rows']}; fail = {p: fails_of(J[p]) for p in RULES}
        out['strict'][m] = {'%.2f' % t: cell(fail, {k for k in keys if pf[k[0]][k[1]] >= t}) for t in FLATDEF}
        out['thresholds'][m] = {'%g deg / %g cm' % (d, c): cell({p: fails_of(J[p], thr_cm=c, rot_deg=d) for p in RULES}, keys) for d, c in THR}
    R = {p: [r for f in load_splits()['micro'] for r in board_rows(p, f)] for p in RULES}
    fail = {p: {(r[0], r[1]) for r, x in zip(R[p], fail_flags(R[p])) if x} for p in RULES}; keys = {(r[0], r[1]) for r in R['grid']}
    out['loose_old_map'] = {'%.2f' % t: cell(fail, {k for k in keys if pf[k[0]].get(k[1]) is not None and pf[k[0]][k[1]] >= t}) for t in LOOSE}
    C = [(g, k, v) for g in ('strict', 'thresholds') for m in out[g] for k, v in out[g][m].items()] + [('loose_old_map', k, v) for k, v in out['loose_old_map'].items()]
    sh = [v['share'] for g, k, v in C if v['judged']]; out['share_range_judged'] = [min(sh), max(sh)]; out['cells'] = len(C); out['judged'] = len(sh)
    out['share_outside_60_90'] = ['%s %s: %.3f' % (g, k, v['share']) for g, k, v in C if v['judged'] and not 0.6 <= v['share'] <= 0.9]
    out['order_flips_flatdef'] = ['%s %s: dpp0.5 %d, grid %d, sd %d' % (g, k, v['dpp0.5'], v['grid'], v['sd']) for g, k, v in C if g != 'thresholds' and not v['order']]
    out['kill'] = 'MET: definition-dependent (%d share cells outside 60-90 %%, %d order flips)' % (len(out['share_outside_60_90']), len(out['order_flips_flatdef'])) \
        if out['share_outside_60_90'] or out['order_flips_flatdef'] else 'not met: share inside 60-90 % in every judged cell, order holds in every flat-definition cell'
    return out


def obj23():
    from kpbench.splits import FLAT
    d = os.path.join(REPO, 'results', 'runs'); per = {}; tot = {'dpp0.5': 0, 'grid': 0}; nflat = 0
    files = sorted(os.path.basename(x) for x in glob.glob(os.path.join(d, 'raco_grid_K100_same_lg', '*.json.gz')))
    for fn in files:
        fid = None; c = {}
        for p in ('dpp0.5', 'grid'):
            J = json.load(gzip.open(os.path.join(d, 'raco_%s_K100_same_lg' % p, fn), 'rt')); rows = J['rows'] if isinstance(J, dict) else J
            fid = fn[:-8]; pf = labels(fid)
            rows = [r for r in rows if pf.get(r[1]) is not None and pf[r[1]] >= FLAT]; c[p] = (int(sum(fail_flags(rows))) if rows else 0, len(rows))
        if c['grid'][1] != c['dpp0.5'][1]:
            raise RuntimeError('FREEZE: %s flat frames differ' % fid)
        nflat += c['grid'][1]; tot['dpp0.5'] += c['dpp0.5'][0]; tot['grid'] += c['grid'][0]
        if c['grid'][1]:
            per[fid] = dict(n=c['grid'][1], dpp=c['dpp0.5'][0], grid=c['grid'][0], diff_pt=round(100 * (c['grid'][0] - c['dpp0.5'][0]) / c['grid'][1], 3))
    if (tot['dpp0.5'], tot['grid'], nflat) != (192, 247, 1813):
        raise RuntimeError('FREEZE: board counts %s of %d, stored 192 / 247 of 1813' % (tot, nflat))
    x = np.array([v['diff_pt'] for v in per.values()]); n = len(x); rng = np.random.default_rng(0)
    sg = rng.choice([-1.0, 1.0], (100000, n)); null = (sg * x).mean(1); p = float((np.abs(null) >= abs(x.mean()) - 1e-12).mean())
    w = np.array([v['n'] for v in per.values()])
    return dict(flights_all=len(files), flights_with_flat=n, counts=dict(dpp=tot['dpp0.5'], grid=tot['grid'], n=nflat),
                frame_weighted_pt=round(100 * (tot['grid'] - tot['dpp0.5']) / nflat, 3), flight_equal_mean_pt=round(float(x.mean()), 3), median_pt=round(float(np.median(x)), 3),
                better=int((x > 0).sum()), worse=int((x < 0).sum()), tied=int((x == 0).sum()), signflip_p_two_sided=round(p, 4), draws=100000,
                flight_equal_min20=dict(n=int((w >= 20).sum()), mean_pt=round(float(x[w >= 20].mean()), 3)), per_flight=per,
                kill=('MET: sign-flip p %.4f > 0.05: not significant at flight level' if p > 0.05 else 'not met: sign-flip p %.4f <= 0.05') % p)


def gtrows():
    ref = {('cube0.5', 'ret10'): 101, ('sd', 'ret10'): 143, ('sd', 'past4'): 195}
    for p in ('cube0.5', 'sd'):
        for m in ('ret10', 'past4'):
            o, rows, _ = evaluate(parse(p), 'micro', 100, 'raco', 'lg', save=True, name=p, mapmode=m, save_picks=True, save_inliers=True, save_gt=True)
            n = int(sum(fail_flags(rows))); st = len(fails_of(load(p, m))); print(p, m, n, st, o['secs'], flush=True)
            if n != st or ref.get((p, m), n) != n:
                raise RuntimeError('FREEZE: %s %s = %d flat fails, stored %d' % (p, m, n, st))


def boot(d, keys, n=10000):
    _, inv = np.unique(block_ids([k[0] for k in keys], [k[1] for k in keys]), return_inverse=True); nb = inv.max() + 1
    s = np.bincount(inv, d, nb); c = np.bincount(inv, None, nb); pick = np.random.default_rng(0).integers(0, nb, (n, nb)); bs = s[pick].sum(1) / c[pick].sum(1)
    return [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]


def trueshare():
    out = {}
    for m in ('ret10', 'past4'):
        T, M, OP, FL = {}, {}, {}, {}
        for p in RULES:
            J = load(p, m, '_pg'); assert len(J['rows']) == 393; f = fails_of(J)
            for r in J['rows']:
                k = (r[0], r[1]); e = J['onplane'][r[0]][str(r[1])]
                T.setdefault(p, {})[k] = len(e[6]); M.setdefault(p, {})[k] = r[5]; OP.setdefault(p, {})[k] = e[0]; FL.setdefault(p, {})[k] = k in f
        keys = sorted(T['grid']); o = dict(rules={})
        for p in RULES:
            sh = np.array([T[p][k] / M[p][k] if M[p][k] else np.nan for k in keys]); op = np.array([np.nan if OP[p][k] is None else OP[p][k] for k in keys]); fl = np.array([FL[p][k] for k in keys])
            med = np.nanmedian(op); t = np.array([T[p][k] for k in keys])
            o['rules'][p] = dict(fails=int(fl.sum()), median_true=float(np.median(t)), mean_true=round(float(t.mean()), 2), median_matches=float(np.median([M[p][k] for k in keys])),
                                 median_share=round(float(np.nanmedian(sh)), 4), mean_share=round(float(np.nanmean(sh)), 4), frames_under_12_true=int((t < 12).sum()),
                                 fails_under_12_true=int((fl & (t < 12)).sum()), onplane_median=round(float(med), 4),
                                 fail_onplane_above=[int(fl[op > med].sum()), int((op > med).sum())], fail_onplane_at_or_below=[int(fl[op <= med].sum()), int((op <= med).sum())])
        for a, b in (('dpp0.5', 'cube0.5'), ('dpp0.5', 'grid')):
            kk = [k for k in keys if M[a][k] and M[b][k]]; d = np.array([T[a][k] / M[a][k] - T[b][k] / M[b][k] for k in kk]); dn = np.array([T[a][k] - T[b][k] for k in keys], float)
            o['%s-%s' % (a, b)] = dict(frames=len(kk), share_diff=round(float(d.mean()), 4), share_ci95=boot(d, kk),
                                       share_per_flight={f: round(float(np.mean([x for x, k in zip(d, kk) if k[0] == f])), 4) for f in sorted({k[0] for k in kk})},
                                       count_diff=round(float(dn.mean()), 2), count_ci95=boot(dn, keys),
                                       count_per_flight={f: round(float(np.mean([x for x, k in zip(dn, keys) if k[0] == f])), 2) for f in sorted({k[0] for k in keys})})
        out[m] = o
    x = out['ret10']['dpp0.5-cube0.5']; lo, hi = x['share_ci95']; pf = list(x['share_per_flight'].values())
    met = lo <= 0 <= hi or (pf[0] > 0) != (pf[1] > 0)
    out['kill'] = ('MET' if met else 'not met') + ': true-share difference dpp0.5 - cube0.5 (ret10) %+.4f [%+.4f, %+.4f], per flight %s' % (x['share_diff'], lo, hi, pf)
    return out


if __name__ == '__main__':
    mode = sys.argv[1]; m = sys.argv[2] if len(sys.argv) > 2 else 'ret10'
    if mode == 'gtrows':
        gtrows(); sys.exit()
    where = {'probe': ('main', 'outlier_ratio_micro_%s' % m), 'flatdef': ('main', 'e2_flatdef_micro'), 'obj23': ('audit', 'obj23_flight_equal'), 'trueshare': ('sub3', 'true_share_micro')}[mode]
    out = probe(m) if mode == 'probe' else globals()[mode]()
    json.dump(out, open(os.path.join(REPO, 'results', where[0], '%s_%s.json' % (where[1], DAY)), 'w'), indent=1)
    if mode == 'obj23': out = {k: v for k, v in out.items() if k != 'per_flight'}
    print(json.dumps(out, indent=1))

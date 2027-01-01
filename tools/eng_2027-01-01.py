"""1 Jan 2027 engineer session, MICRO (393 flat, screening). Rules: results/main/kill_lines_2027-01-01.md (committed first).
    python tools/eng_2027-01-01.py dump  [ret10|past4]   shared: matches of the all-rule fails at unlimited K -> cache/match_dump_<map>.npz
    python tools/eng_2027-01-01.py draws [ret10|past4]   MAIN objection 34: the solver with 2 000 000 draws on the frames with >= 12 true matches
    python tools/eng_2027-01-01.py cand16                SUB1: true-match share, rules 1-3 + block intervals, stored _pg rows
    python tools/eng_2027-01-01.py covis [ret10|past4]   SUB3 objection 35: covisibility of every flat query with its map keyframes
Toy (draws): 1700 matches, 24 true = 1.4 %; OpenCV draws 4 points for AP3P, all true with probability 0.014^4 = 3.8e-8."""
import os, sys, json, gzip, time, importlib.util
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from kpbench.cache import REPO, Cands
from kpbench.data import Flight, to3d, DEPTH_MAX, W, H
from kpbench.splits import load as load_splits
from kpbench import bench
from kpbench.bench import KMAT
from kpbench.evaluate import gt_consistent
from kpbench.mapmodes import near_fn, needs_all

_s = importlib.util.spec_from_file_location('e30', os.path.join(HERE, 'eng_2026-12-30.py')); e30 = importlib.util.module_from_spec(_s); _s.loader.exec_module(e30)
DAY = '2027-01-01'; EV = e30.EV; RULES = e30.RULES; DRAWS = 2000000


def dump_path(m):
    return os.path.join(REPO, 'cache', 'match_dump_%s.npz' % m)


def stored_probe(m):
    return json.load(gzip.open(os.path.join(EV, 'outlier_probe_%s.json.gz' % m), 'rt'))['frames']


def dump(m):
    """matches of every all-rule fail at unlimited K, as on 30 Dec; raises unless n / true / true-by-confidence equal the 30 Dec file"""
    g = e30.allfail_groups(m); frames = set.union(*g.values()); S = stored_probe(m); out = {}; t0 = time.time()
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
            mq, pairs, conf = e30.match_conf(np.stack([u, v], 1), de, [(MAP[k][2], MAP[k][1]) for k in near])
            obj = np.array([MAP[near[ki]][0][pi] for ki, pi in pairs]).reshape(-1, 3); img = np.stack([u[mq], v[mq]], 1)
            gt = gt_consistent(obj, img, Rq, tq); isgt = np.zeros(len(mq), bool); isgt[gt] = True; order = np.argsort(-conf, kind='stable')
            key = '%s:%d' % (fid, q); st = S[key]
            if (len(mq), len(gt), ''.join('1' if x else '0' for x in isgt[order])) != (st['n'], st['true'], st['gt_by_conf']):
                raise RuntimeError('FREEZE: %s matches differ from the 30 Dec file' % key)
            for nm, a in (('obj', obj), ('img', img), ('conf', conf), ('R', Rq), ('t', tq), ('near', np.array(near))):
                out['%s|%s' % (key, nm)] = a
        print(fid, len(qs), round(time.time() - t0), flush=True)
    os.makedirs(os.path.dirname(dump_path(m)), exist_ok=True); np.savez_compressed(dump_path(m), **out)
    return dict(map=m, frames=len(frames), secs=round(time.time() - t0, 1), freeze='n / true / true-by-confidence equal the 30 Dec file on every frame')


def load_dump(m):
    d = np.load(dump_path(m)); keys = sorted({k.split('|')[0] for k in d.files})
    return {k: {nm: d['%s|%s' % (k, nm)] for nm in ('obj', 'img', 'conf', 'R', 't', 'near')} for k in keys}


def pnp_iters(obj, img, Rq, tq, iters):
    """bench.pnp at seed 0 with the draw limit as a parameter -> pass (2 deg / 25 cm), inliers, position error cm, rotation error deg"""
    if len(obj) < 6:
        return False, 0, None, None
    o = np.ascontiguousarray(obj.reshape(-1, 1, 3), dtype=np.float64); i = np.ascontiguousarray(img.reshape(-1, 1, 2), dtype=np.float64)
    try:
        cv2.setRNGSeed(0)
        ok, rvec, tvec, inl = cv2.solvePnPRansac(o, i, KMAT, None, reprojectionError=3.0, iterationsCount=int(iters), confidence=0.9999, flags=cv2.SOLVEPNP_AP3P)
        if not ok or inl is None or len(inl) < 6:
            return False, 0, None, None
        inl = inl.ravel(); rvec, tvec = cv2.solvePnPRefineLM(o[inl], i[inl], KMAT, None, rvec, tvec)
    except cv2.error:
        return False, 0, None, None
    R = cv2.Rodrigues(rvec)[0]; c = -R.T @ tvec.ravel(); err = 100 * np.linalg.norm(c - tq)
    rot = np.degrees(np.arccos(np.clip((np.trace(R.T.T @ Rq) - 1) / 2, -1, 1)))
    return bool(not (err > 25 or rot > 2)), int(len(inl)), round(float(err), 1), round(float(rot), 2)


def need99(share, k):
    return float(np.log(0.01) / np.log1p(-share ** k)) if 0 < share < 1 else (1.0 if share >= 1 else float('inf'))


def draws(m):
    D = load_dump(m); S = stored_probe(m); per = {}; t0 = time.time()
    base = {k: pnp_iters(d['obj'], d['img'], d['R'], d['t'], 2000)[0] for k, d in D.items()}
    bad = [k for k in D if base[k] != S[k]['base']]
    if bad:
        raise RuntimeError('FREEZE: 2000-draw pass differs from the 30 Dec file on %d frames' % len(bad))
    for k in sorted(D):
        d = D[k]; n = len(d['obj']); tr = S[k]['true']
        if tr < 12: continue
        t1 = time.time(); ok, ninl, err, rot = pnp_iters(d['obj'], d['img'], d['R'], d['t'], DRAWS); sh = tr / n
        per[k] = dict(n=n, true=tr, share=round(sh, 4), need3=need99(sh, 3), need4=need99(sh, 4), base=base[k], oracle=S[k]['oracle'], passed=ok, inliers=ninl, err_cm=err, rot_deg=rot, secs=round(time.time() - t1, 1))
        print(k, per[k], flush=True)
    E = list(per.values()); n = len(E); p = sum(e['passed'] for e in E); half = (n + 1) // 2
    o = dict(map=m, draws=DRAWS, frames_all=len(D), base_passed_all=sum(base.values()), frames=n, passed=p, passed_at_2000=sum(e['base'] for e in E),
             passed_true_only=sum(e['oracle'] for e in E), median_share=round(float(np.median([e['share'] for e in E])), 4),
             need4_within_draws=[sum(e['passed'] for e in E if e['need4'] <= DRAWS), sum(e['need4'] <= DRAWS for e in E)],
             need3_within_draws=[sum(e['passed'] for e in E if e['need3'] <= DRAWS), sum(e['need3'] <= DRAWS for e in E)],
             need4_beyond=[sum(e['passed'] for e in E if e['need4'] > DRAWS), sum(e['need4'] > DRAWS for e in E)],
             median_secs=float(np.median([e['secs'] for e in E])), max_secs=max(e['secs'] for e in E), secs=round(time.time() - t0, 1), per_frame=per)
    Fl = [e for e in E if not e['passed']]
    o['failing'] = dict(n=len(Fl), wrong_consensus_larger_than_true_set=sum(e['inliers'] > e['true'] for e in Fl), median_inliers=float(np.median([e['inliers'] for e in Fl])),
                        median_true=float(np.median([e['true'] for e in Fl])), median_ratio=round(float(np.median([e['inliers'] / e['true'] for e in Fl])), 2),
                        rot_ok_pos_off=sum(e['rot_deg'] <= 2 for e in Fl), rot_off=sum(e['rot_deg'] > 2 for e in Fl),
                        median_err_cm=float(np.median([e['err_cm'] for e in Fl])), median_rot_deg=float(np.median([e['rot_deg'] for e in Fl])),
                        err_under_1m=sum(e['err_cm'] <= 100 for e in Fl), err_1_to_5m=sum(100 < e['err_cm'] <= 500 for e in Fl), err_over_5m=sum(e['err_cm'] > 500 for e in Fl))
    o['kill'] = ('MET in this setting: %d of %d pass with 2 million draws (< %d)' if p < half else 'NOT met in this setting: %d of %d pass with 2 million draws (>= %d)') % (p, n, half)
    return o


def cand16():
    from scipy.stats import binomtest, norm
    from kpbench.sub1_ferranti import lofo
    from kpbench.sub1 import boot_se
    from sub1_cand14_score import auroc, holm, flight_boot
    REF = {'ret10': [123, 143, 92, 101], 'past4': [187, 195, 169, 173]}; CON = [('grid', 'sd'), ('dpp0.5', 'sd')]; rng = np.random.default_rng(0); out = {}

    def rule1(D):
        fl = np.array([k[0] for d in D for k in d]); y = np.array([v[0] for d in D for v in d.values()], float)
        ln = np.log1p(np.array([v[1] for d in D for v in d.values()], float)); s = np.array([v[2] for d in D for v in d.values()], float)
        ok = y == 0; b = lofo(fl, ln[:, None], y); f = lofo(fl, np.stack([ln, s], 1), y)
        d = lambda i: auroc(-f[i], ok[i]) - auroc(-b[i], ok[i]); bs = flight_boot(fl, d, rng, 2000)
        return float(d(np.arange(len(y)))), float(np.nanquantile(bs, 0.025)), float(np.mean(bs <= 0)), float(auroc(s, ok))

    for m in ('ret10', 'past4'):
        T = {}
        for p, ref in zip(RULES, REF[m]):
            J = e30.load(p, m, '_pg'); f = e30.fails_of(J)
            if len(J['rows']) != 393 or len(f) != ref:
                raise RuntimeError('FREEZE: %s %s %d rows, %d flat fails (stored 393, %d)' % (p, m, len(J['rows']), len(f), ref))
            T[p] = {(r[0], r[1]): ((r[0], r[1]) in f, int(r[6] or 0), len(J['onplane'][r[0]][str(r[1])][6]) / r[5] if r[5] else 0.0) for r in J['rows']}
        o = dict(per_rule={}, contrast={}); p1, p2, p3 = {}, {}, {}
        for p in RULES:
            f = np.array([v[0] for v in T[p].values()]); s = np.array([v[2] for v in T[p].values()]); d, lo, pv, a = rule1([T[p]])
            o['per_rule'][p] = dict(fails=int(f.sum()), mean_S=round(float(s.mean()), 4), median_pass=round(float(np.median(s[~f])), 4), median_fail=round(float(np.median(s[f])), 4),
                                    zero_S=int((s == 0).sum()), auroc_S=round(a, 4), within_rule_dauroc=round(d, 4), within_rule_lo=round(lo, 4))
        for un, st in CON:
            k = '%s|%s' % (un, st); c = {}; d, lo, pv, _ = rule1([T[un], T[st]]); p1[k] = pv; c['rule1'] = dict(dauroc=round(d, 4), lo=round(lo, 4), p=round(pv, 4))
            keys = sorted(T[un]); a = np.array([T[un][x][2] for x in keys]); b = np.array([T[st][x][2] for x in keys])
            fa = np.array([T[un][x][0] for x in keys]); fb = np.array([T[st][x][0] for x in keys])
            _, inv = np.unique(['%s:%d' % (x[0], x[1] // 20) for x in keys], return_inverse=True); z = float((a - b).mean() / boot_se(a - b, inv)); p2[k] = float(norm.sf(z))
            c['rule2'] = dict(d_mean=round(float((a - b).mean()), 4), z=round(z, 2), ci95_blocks=e30.boot(a - b, keys),
                              per_flight={f: round(float(np.mean([x for x, kk in zip(a - b, keys) if kk[0] == f])), 4) for f in sorted({kk[0] for kk in keys})})
            one = fa != fb; good = np.where(~fa[one], a[one], b[one]); badv = np.where(~fa[one], b[one], a[one]); win = int((good > badv).sum()); n = int((good != badv).sum())
            p3[k] = float(binomtest(win, n, alternative='greater').pvalue) if n else 1.0; c['rule3'] = dict(n=int(one.sum()), wins=win, share=round(win / n, 3) if n else None, p=round(p3[k], 4))
            o['contrast'][k] = c
        h1, h2, h3 = holm(p1, 0.025), holm(p2, 0.025), holm(p3, 0.05)
        for k, c in o['contrast'].items():
            c['rule1']['ok'] = bool(c['rule1']['dauroc'] >= 0.01 and c['rule1']['lo'] > 0 and h1[k]); c['rule2']['ok'] = bool(c['rule2']['z'] >= 2.5 and h2[k])
            c['rule3']['ok'] = bool((c['rule3']['share'] or 0) >= 0.70 and h3[k])
        o['pass'] = bool(all(c[r]['ok'] for c in o['contrast'].values() for r in ('rule1', 'rule2', 'rule3'))); out[m] = o
    lo, hi = out['ret10']['contrast']['dpp0.5|sd']['rule2']['ci95_blocks']
    out['kill_dispatch'] = ('MET' if lo <= 0 <= hi else 'not met') + ': dpp0.5 - sd true-match share ret10 [%+.4f, %+.4f] (20-frame blocks)' % (lo, hi)
    failed = ['%s %s %s' % (m, k, r) for m in ('ret10', 'past4') for k, c in out[m]['contrast'].items() for r in ('rule1', 'rule2', 'rule3') if not c[r]['ok']]
    out['kill_tally'] = ('MET: %d of 12 rule cells fail (%s): tally 0 of 14' % (len(failed), '; '.join(failed))) if failed else 'not met: rules 1-3 pass in every cell (screening flag)'
    return out


def covis(m):
    """C per flat query: share of its candidates with depth that are visible (inside, depth within 5 %) in >= 1 map keyframe"""
    S = stored_probe(m); J = e30.load('dpp0.5', m); fail = e30.fails_of(J); per = {}; DEP = {}; t0 = time.time()
    for fid in load_splits()['micro']:
        F = Flight(fid); C = Cands(F.slug, 'raco'); near_of = near_fn(F, C, m)
        for q in sorted(r[1] for r in J['rows'] if r[0] == fid):
            u, v, s, z, de = C.frame(q); i = z < DEPTH_MAX; Rq, tq = F.cam_pose(q); X = to3d(u[i], v[i], z[i]) @ Rq.T + tq; vis = []; ratio = []
            for k in near_of(q):
                if (fid, k) not in DEP:
                    DEP[(fid, k)] = F.depth(k)
                Rk, tk = F.cam_pose(k); Xc = (X - tk) @ Rk; zc = Xc[:, 2]; ok = zc > 1e-6; pr = (Xc @ KMAT.T)[:, :2] / np.where(ok, zc, 1.0)[:, None]
                px = np.round(pr).astype(int); ok &= (px[:, 0] >= 0) & (px[:, 0] < W) & (px[:, 1] >= 0) & (px[:, 1] < H)
                d = np.full(len(X), np.inf); d[ok] = DEP[(fid, k)][px[ok, 1], px[ok, 0]]; ok &= np.abs(d - zc) < 0.05 * zc
                vis.append(ok); ratio.append(float(np.median(zc[ok] / z[i][ok])) if ok.any() else None)
            n = int(i.sum()); V = np.array(vis).reshape(len(vis), n) if vis else np.zeros((0, n), bool); b = int(V.sum(1).argmax()) if len(V) and n else None
            key = '%s:%d' % (fid, q)
            per[key] = dict(n=n, C=round(float(V.any(0).mean()), 4) if n and len(V) else 0.0, best=round(float(V.sum(1).max() / n), 4) if n and len(V) else 0.0,
                            depth_ratio_best=ratio[b] if b is not None else None, kfs=len(vis), dpp_fail=(fid, q) in fail, allfail=key in S,
                            true=S[key]['true'] if key in S else None)
        print(fid, round(time.time() - t0), flush=True)
    st = [e for e in per.values() if e['allfail'] and e['true'] < 12]; sol = [e for e in per.values() if e['allfail'] and e['true'] >= 12]; ps = [e for e in per.values() if not e['dpp_fail']]
    cnt = lambda E, t: sum(e['C'] < t for e in E); med = lambda E, f='C': round(float(np.median([e[f] for e in E if e[f] is not None])), 4) if E else None
    o = dict(map=m, frames=len(per), starved=len(st), lack_010=cnt(st, 0.10), lack_005=cnt(st, 0.05), lack_030=cnt(st, 0.30), median_C_starved=med(st), median_best_starved=med(st, 'best'),
             median_depth_ratio_starved=med(st, 'depth_ratio_best'), solvable=len(sol), solvable_lack_010=cnt(sol, 0.10), median_C_solvable=med(sol),
             passing=len(ps), passing_lack_010=cnt(ps, 0.10), median_C_passing=med(ps), median_best_passing=med(ps, 'best'), median_depth_ratio_passing=med(ps, 'depth_ratio_best'),
             starved_C_quartiles=[round(float(x), 3) for x in np.percentile([e['C'] for e in st], [10, 25, 50, 75, 90])],
             passing_C_quartiles=[round(float(x), 3) for x in np.percentile([e['C'] for e in ps], [10, 25, 50, 75, 90])], secs=round(time.time() - t0, 1), per_frame=per)
    want = {'ret10': 42, 'past4': 105}[m]
    if len(st) != want:
        raise RuntimeError('FREEZE: %d starved frames, stored %d' % (len(st), want))
    half = len(st) // 2 + 1
    o['kill'] = ('MET: %d of %d starved frames lack covisibility (C < 0.10; >= %d)' if o['lack_010'] >= half else 'not met: %d of %d starved frames lack covisibility (C < 0.10; < %d)') % (o['lack_010'], len(st), half)
    return o


if __name__ == '__main__':
    mode = sys.argv[1]; m = sys.argv[2] if len(sys.argv) > 2 else 'ret10'
    if mode == 'dump':
        print(json.dumps(dump(m))); sys.exit()
    where = {'draws': ('main', 'draws2m_micro_%s' % m), 'cand16': ('sub1', 'cand16_read'), 'covis': ('sub3', 'covis_micro_%s' % m)}[mode]
    out = cand16() if mode == 'cand16' else globals()[mode](m)
    json.dump(out, open(os.path.join(REPO, 'results', where[0], '%s_%s.json' % (where[1], DAY)), 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'per_frame'}, indent=1))

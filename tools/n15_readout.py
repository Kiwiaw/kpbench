"""N15 read-out (T64 step 3): G_claim, G_layout, kappa and the one pre-registered KILL / KEEP read, FRESH-1 flat K400.

  python tools/n15_readout.py --self-test                                  # planted values on the committed FRESH-1 layout, no control data
  python tools/n15_readout.py --random-run <run> --rspread-run <run>       # the real read (Euler rows in results/runs), prints, writes nothing

Prereg: results/sub3/n15_layout_control_prereg.md. Arm strings, seeds, claim runs and bootstrap settings are read from
results/sub3/n15_arms_frozen.json (single source; not copied here).
  G_claim  = rep5(dpp0.5) - rep5(cube0.5)          on the common frames
  G_layout = rep5(n15_rspread) - rep5(n15_random)  on the same frames
  KILL: block-bootstrap 95 % interval of (G_claim - G_layout) includes 0 or lies below it.
  KEEP: that interval above 0 AND kappa(dpp0.5) > kappa(cube0.5) in >= 10 of 13 flights; otherwise INCONCLUSIVE.
  kappa per flight = (rep - rep_rspread) / (1 - rep_rspread) on flight means. Toy: 0.40 vs 0.25 -> 0.20.
"""
import argparse, json, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpbench.stats import paired_diff, block_ids
from n15_layout_controls import kappa

FROZEN = os.path.join(ROOT, 'results', 'sub3', 'n15_arms_frozen.json')
ARMS = ('dpp', 'cube', 'rspread', 'random')


def frozen():
    return json.load(open(FROZEN))


def flat_frames(runs, cfg):
    """(flight, q, {arm: rep5}) on flat frames with rep5 in every given run (runs: arm -> run name)"""
    from audit_e1_second import read
    R = {k: read(v) for k, v in runs.items()}; col = cfg['frames']['rep5_column']; fl, qs, V = [], [], {k: [] for k in R}
    first = next(iter(R.values()))
    for f in sorted(first):
        lab = json.load(open(os.path.join(ROOT, 'results', 'labels', f + '.json')))
        for q in sorted(first[f]):
            if (lab[str(q)].get('plane_frac') or -1) < 0.85: continue
            if all(f in R[k] and q in R[k][f] and R[k][f][q][col] is not None for k in R):
                fl.append(f); qs.append(q)
                for k in R: V[k].append(R[k][f][q][col])
    return np.array(fl), np.array(qs), {k: np.array(v, float) for k, v in V.items()}


def readout(fl, qs, rep, cfg):
    """rep: arm -> per-frame rep5 (same frames). -> dict with G values, intervals, kappa, verdict, validity"""
    b = cfg['bootstrap']; nb, seed = b['n_boot'], b['seed_list'][0]; blk = block_ids(fl, qs, b['block_frames'])
    gc_v, gl_v = rep['dpp'] - rep['cube'], rep['rspread'] - rep['random']
    gc = paired_diff(rep['dpp'], rep['cube'], blk, nb, seed); gl = paired_diff(rep['rspread'], rep['random'], blk, nb, seed)
    dd = paired_diff(gc_v, gl_v, blk, nb, seed)                       # (G_claim - G_layout), points -> /100
    F = sorted(set(fl)); n = np.array([(fl == f).sum() for f in F]); s = np.array([(gl_v[fl == f]).sum() for f in F])
    pick = np.random.default_rng(b['flight_cluster_seed_list'][0]).integers(0, len(F), (nb, len(F)))
    gl_cl = np.percentile(s[pick].sum(1) / n[pick].sum(1), [2.5, 97.5])
    m = {a: np.array([rep[a][fl == f].mean() for f in F]) for a in ARMS}
    kd, kc = kappa(m['dpp'], m['rspread']), kappa(m['cube'], m['rspread']); kwin = int((kd > kc).sum())
    lo = dd[1] / 100
    verdict = 'KILL' if lo <= 0 else ('KEEP' if kwin >= 10 else 'INCONCLUSIVE')
    if len(F) != cfg['frames']['flights']: verdict = 'INVALID'                # validity before the read: no verdict
    v = cfg['validity']; pd, pc = rep['dpp'].mean(), rep['cube'].mean()
    valid = dict(n=len(fl), flights=len(F), flights_ok=len(F) == cfg['frames']['flights'],
                 pooled_ok=abs(pd - v['pooled_claim_rep5']['dpp0.5']) <= v['tol'] and abs(pc - v['pooled_claim_rep5']['cube0.5']) <= v['tol'])
    return dict(G_claim=gc[0] / 100, G_claim_ci=(gc[1] / 100, gc[2] / 100), G_layout=gl[0] / 100, G_layout_ci=(gl[1] / 100, gl[2] / 100),
                G_layout_cluster_ci=tuple(gl_cl), diff=dd[0] / 100, diff_ci=(dd[1] / 100, dd[2] / 100), flights=F, n_f=n,
                kappa_dpp=kd, kappa_cube=kc, kappa_wins=kwin, verdict=verdict, sign_caveat=gl[0] < 0, valid=valid,
                pooled=dict((a, rep[a].mean()) for a in ARMS))


def plant(fl, means, rng):
    """per-frame rep5: planted flight mean + shared frame term + own term, both zero-mean inside each flight (flight means exact)"""
    F = sorted(set(fl)); out = {}; common = np.zeros(len(fl))
    for f in F:
        i = fl == f; e = rng.normal(0, 0.03, i.sum()); common[i] = e - e.mean()
    for a in ARMS:
        x = np.empty(len(fl))
        for j, f in enumerate(F):
            i = fl == f; e = rng.normal(0, 0.015, i.sum()); x[i] = means[a][j] + common[i] + e - e.mean()
        out[a] = x
    return out


def layout():
    """committed FRESH-1 flat layout (flight, frame) from the claim rows; synthetic 13-flight fallback if rows are absent"""
    cfg = frozen()
    try:
        fl, qs, V = flat_frames({'dpp': cfg['claim_runs']['dpp0.5_K400'], 'cube': cfg['claim_runs']['cube0.5_K400']}, cfg)
        F = sorted(set(fl)); return fl, qs, np.array([V['dpp'][fl == f].mean() for f in F]), np.array([V['cube'][fl == f].mean() for f in F]), 'committed'
    except (OSError, KeyError):
        n = [186, 177, 20, 99, 124, 233, 111, 217, 121, 338, 297, 60, 80]
        fl = np.concatenate([['F%02d' % i] * k for i, k in enumerate(n)]); qs = np.concatenate([np.arange(k) for k in n])
        c = np.linspace(0.13, 0.38, 13); return fl, qs, c + 0.1063, c, 'synthetic'


def self_test():
    cfg = frozen(); fl, qs, md, mc, src = layout(); F = sorted(set(fl)); n = np.array([(fl == f).sum() for f in F]); w = n / n.sum()
    G_C = float(w @ (md - mc))
    def case(name, g_layout, md_=md, drop=None):
        mr = mc - 0.02; m = dict(dpp=md_, cube=mc, rspread=mr, random=mr - g_layout)
        rep = plant(fl, m, np.random.default_rng(7)); keep = np.ones(len(fl), bool) if drop is None else fl != drop
        r = readout(fl[keep], qs[keep], {a: rep[a][keep] for a in ARMS}, cfg)
        kp = kappa(md_, mr)[[f != drop for f in F]]; kpc = kappa(mc, mr)[[f != drop for f in F]]
        r['planted'] = dict(G_claim=float(w @ (md_ - mc)) if drop is None else None, G_layout=g_layout)
        r['kappa_err'] = float(max(np.abs(r['kappa_dpp'] - kp).max(), np.abs(r['kappa_cube'] - kpc).max())); r['name'] = name
        return r
    # E: dpp below cube in 4 flights, others raised so the pooled G_claim stays the same -> kappa 9 of 13
    sh = md - mc; neg = np.argsort(n)[-4:]; d = sh.copy(); d[neg] = -0.02; rest = np.setdiff1d(np.arange(13), neg)
    d[rest] *= (G_C - w[neg] @ d[neg]) / (w[rest] @ d[rest])
    C = [(case('A planted KEEP', 0.030), 'KEEP'), (case('B G_layout = G_claim', G_C), 'KILL'), (case('C G_layout > G_claim', 0.150), 'KILL'),
         (case('D G_layout < 0 (sign caveat)', -0.020), 'KEEP'), (case('E interval > 0, kappa 9/13', 0.030, mc + d), 'INCONCLUSIVE'),
         (case('F one flight missing', 0.030, drop=F[0]), 'INVALID')]
    ok = True; L = []
    for r, want in C:
        p = r['planted']; rec_ok = abs(r['G_layout'] - p['G_layout']) < 1e-9 and r['kappa_err'] < 1e-9 and (p['G_claim'] is None or abs(r['G_claim'] - p['G_claim']) < 1e-9)
        cov = p['G_claim'] is None or r['diff_ci'][0] <= p['G_claim'] - p['G_layout'] <= r['diff_ci'][1]
        good = r['verdict'] == want and rec_ok and cov and (r['valid']['flights_ok'] == (want != 'INVALID'))
        if want == 'KEEP' and r['name'].startswith('A'): good = good and r['valid']['pooled_ok']
        if r['name'].startswith('D'): good = good and r['sign_caveat']
        ok &= good
        L.append('| %s | %s | %s | %.4f | %.4f | %+.4f [%+.4f, %+.4f] | %d / 13 | %.1e | %d / %d | %s | %s | %s |' % (
            r['name'], 'n/a' if p['G_claim'] is None else '%.4f' % p['G_claim'], '%.4f' % p['G_layout'], r['G_claim'], r['G_layout'],
            r['diff'], r['diff_ci'][0], r['diff_ci'][1], r['kappa_wins'], r['kappa_err'], r['valid']['n'], r['valid']['flights'],
            r['verdict'], want, 'PASS' if good else 'FAIL'))
    rA = C[0][0]
    return ok, src, L, rA


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--self-test', action='store_true')
    ap.add_argument('--random-run'); ap.add_argument('--rspread-run'); a = ap.parse_args()
    if a.self_test:
        ok, src, L, rA = self_test()
        print('layout: %s FRESH-1 flat frames' % src)
        print('| case | planted G_claim | planted G_layout | rec G_claim | rec G_layout | G_claim - G_layout [95 % block] | kappa dpp > cube | max kappa err | n | flights | verdict | expected | check |')
        print('\n'.join(L))
        print('case A pooled dpp / cube / rspread / random: %s; G_layout cluster CI [%+.4f, %+.4f]' % (
            ' / '.join('%.4f' % rA['pooled'][k] for k in ARMS), *rA['G_layout_cluster_ci']))
        print('self-test %s' % ('PASS' if ok else 'FAIL')); sys.exit(0 if ok else 1)
    cfg = frozen(); runs = dict(dpp=cfg['claim_runs']['dpp0.5_K400'], cube=cfg['claim_runs']['cube0.5_K400'], rspread=a.rspread_run, random=a.random_run)
    fl, qs, V = flat_frames(runs, cfg); r = readout(fl, qs, V, cfg)
    print('n %d, flights %d, validity %s; G_claim %+.4f, G_layout %+.4f [%+.4f, %+.4f] (cluster [%+.4f, %+.4f]); G_claim - G_layout %+.4f [%+.4f, %+.4f]; kappa %d / 13; %s%s' % (
        r['valid']['n'], r['valid']['flights'], r['valid'], r['G_claim'], r['G_layout'], *r['G_layout_ci'], *r['G_layout_cluster_ci'], r['diff'], *r['diff_ci'],
        r['kappa_wins'], r['verdict'], ' (G_layout < 0: spread does not explain the gap)' if r['sign_caveat'] else ''))


if __name__ == '__main__':
    main()

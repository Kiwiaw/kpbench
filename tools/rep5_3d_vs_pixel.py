"""SUB3 2026-12-17: paired rep5 dpp0.5 minus dpp2d120a1 on the FRESH-1 K100 gate rows (flat and all frames).
Read rule: results/sub3/rep5_3d_vs_pixel_2026-12-17.md. Prints markdown to append. kpbench.stats imported read-only.
  python tools/rep5_3d_vs_pixel.py [--check-only]
"""
import gzip, json, math, os, sys
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from kpbench.stats import paired_diff, block_ids, sign_test  # noqa: E402

FLAT = 0.85  # kpbench.splits.FLAT
RUNS = os.path.join(REPO, 'results', 'runs')
A = 'raco_dpp0.5_K100_same_lg_g-dpp2d120a1-fresh'
B = 'raco_dpp2d120a1_K100_same_lg_g-dpp2d120a1-fresh'
N_BOOT, SEED = 10000, 0


def load(rid):
    d = os.path.join(RUNS, rid); meta = json.load(open(os.path.join(d, 'meta.json')))
    out = {}
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.json.gz'):
            j = json.load(gzip.open(os.path.join(d, fn), 'rt')); out[j['flight']] = j['rows']
    return meta, out


def val(x):
    return x is not None and not (isinstance(x, float) and math.isnan(x))


def main():
    ma, ra = load(A); mb, rb = load(B)
    assert sorted(ra) == sorted(rb) and len(ra) == 14, (len(ra), len(rb))
    print('### Step 1: rep5 column\n')
    ok = True
    for name, m, r in ((A, ma, ra), (B, mb, rb)):
        has = 'rep5' in m.get('cols', [])
        j = m['cols'].index('rep5') if has else None
        n = sum(len(v) for v in r.values())
        nn = sum(1 for v in r.values() for x in v if has and len(x) > j and val(x[j])) if has else 0
        print('- %s: rep5 in cols = %s, rows %d, non-NaN %d (%.2f %%) [P]' % (name, has, n, nn, 100 * nn / n))
        ok &= has and nn > 0
    if not ok or '--check-only' in sys.argv:
        print('\nNOT EVALUABLE' if not ok else ''); return
    j = ma['cols'].index('rep5'); assert mb['cols'].index('rep5') == j
    flights = sorted(ra)
    print('\n### Step 2-3: paired rep5 dpp0.5 - dpp2d120a1 [P]\n')
    summ = {}
    for sub in ('flat', 'all'):
        d, fl, qs, a_all, b_all, per = [], [], [], [], [], []
        for f in flights:
            lab = json.load(open(os.path.join(REPO, 'results', 'labels', f.replace('/', '_') + '.json')))
            xa, xb = ra[f], rb[f]
            assert [r[1] for r in xa] == [r[1] for r in xb], f
            a, b = [], []
            for x, y in zip(xa, xb):
                pf = lab[str(x[1])].get('plane_frac')
                if sub == 'flat' and not (pf is not None and pf >= FLAT):
                    continue
                if not (val(x[j]) and val(y[j])):
                    continue
                a.append(x[j]); b.append(y[j]); fl.append(f); qs.append(x[1])
            a_all += a; b_all += b; d += list(np.subtract(a, b))
            per.append((f, len(a), np.mean(a) if a else None, np.mean(b) if b else None))
        a_all, b_all = np.array(a_all, float), np.array(b_all, float)
        diff, lo, hi = paired_diff(a_all, b_all, block_ids(np.array(fl), qs), n_boot=N_BOOT, seed=SEED)
        diff, lo, hi = diff / 100, lo / 100, hi / 100
        bet = sum(1 for _, n, x, y in per if n and x > y); wor = sum(1 for _, n, x, y in per if n and x < y)
        tie = sum(1 for _, n, x, y in per if n and x == y); zero = [f for f, n, _, _ in per if not n]
        p2 = min(1.0, 2 * sign_test(max(bet, wor), min(bet, wor))) if bet + wor else 1.0
        verdict = 'PASS' if (lo > 0 and bet >= 10) else 'no rep5 edge'
        summ[sub] = (diff, lo, hi, bet, wor, tie, p2, verdict)
        print('#### %s (n paired = %d)\n' % (sub, len(a_all)))
        print('| flight | n | rep5 dpp0.5 | rep5 dpp2d120a1 | diff |\n|---|---|---|---|---|')
        for f, n, x, y in per:
            print('| %s | %d | %s | %s | %s |' % (f, n, '%.4f' % x if n else '-', '%.4f' % y if n else '-', '%+.4f' % (x - y) if n else '-'))
        print('\n- means: dpp0.5 %.4f, dpp2d120a1 %.4f [P]' % (a_all.mean(), b_all.mean()))
        print('- diff %+.4f [%+.4f, %+.4f] (95 %% block CI, 20-frame blocks, seed %d, %d boot) [P]' % (diff, lo, hi, SEED, N_BOOT))
        print('- flights: %d better / %d worse / %d tie for dpp0.5; zero-%s flights: %s; two-sided sign p %.4f [P]'
              % (bet, wor, tie, sub, ', '.join(zero) or 'none', p2))
        print('- rule: CI lower > 0 %s, >= 10/14 better %s -> **%s**\n' % (lo > 0, bet >= 10, verdict))
    print('### Verdict [P]\n')
    for sub, (diff, lo, hi, bet, wor, tie, p2, v) in summ.items():
        print('- %s: %+.4f [%+.4f, %+.4f], %d/%d/%d, p %.4f -> %s' % (sub, diff, lo, hi, bet, wor, tie, p2, v))


if __name__ == '__main__':
    main()

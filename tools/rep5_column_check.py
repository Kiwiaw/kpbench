"""SUB2 laptop audit: second-method recompute of the leaderboard rep5 column (raco, K100, same map, LightGlue, 31 flights).

  python tools/rep5_column_check.py   -> results/audit/rep5_column_2026-12-17.md

Board definition (kpbench/leaderboard.py, read, not reused): rep5 = mean over ALL query frames of the 31 flights,
frames pooled (not per-flight means), rows with rep5 None dropped. Published values = git HEAD results/leaderboard.json
(the working copy is locally modified by another session).
Method 2 here: own pandas loading of results/runs/<rid>/<slug>.json.gz (file list as tools/t65_frontier.py:
kpbench.data FLIGHTS x slug), own labels read (plane_frac >= 0.85 = flat, None = not flat, as the board),
own aggregation. Paired CI of sd - dpp0.5 on rep5, flight blocks, pairs with both rep5 present:
  (a) kpbench.rep5_paired.paired_ci (repo function, read-only) with blocks = flight id, seed 0, 1000 boots
  (b) own numpy flight-resampling bootstrap (ratio of summed diffs / summed counts), seed 20261217, 1000 boots
Kill: any |recomputed - published| > 0.0005, or max CI endpoint gap (a) vs (b) > 0.0018 -> FAIL.
"""
import os, sys, json, gzip, subprocess
import numpy as np
import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from kpbench.data import FLIGHTS, slug          # file list only
from kpbench.rep5_paired import paired_ci        # way (a), read-only use
from kpbench.stats import block_ids

PICKERS = ['dpp0.5', 'cube0.5', 'grid', 'sd']
TOL_MEAN, TOL_GAP = 0.0005, 0.0018
OUT = os.path.join(REPO, 'results', 'audit', 'rep5_column_2026-12-17.md')


def published():
    txt = subprocess.run(['git', 'show', 'HEAD:results/leaderboard.json'], cwd=REPO, capture_output=True, text=True, check=True).stdout
    d = json.loads(txt); assert d['det'] == 'raco' and d['K'] == 100 and d['map'] == 'same'
    return {e['picker']: e for e in d['runs']}, d['generated']


def load(picker, flat_map):
    parts = []
    for f in FLIGHTS:
        fn = os.path.join(REPO, 'results', 'runs', 'raco_%s_K100_same_lg' % picker, slug(f) + '.json.gz')
        with gzip.open(fn, 'rt') as fh:
            j = json.load(fh)
        rows = j['rows']; assert j['flight'] == f   # row col 0 is 0 in these files; flight id taken from the file
        df = pd.DataFrame({'flight': [f] * len(rows), 'q': [int(r[1]) for r in rows],
                           'rep5': pd.to_numeric(pd.Series([r[8] for r in rows], dtype=object), errors='coerce')})
        parts.append(df)
    df = pd.concat(parts, ignore_index=True)
    df['flat'] = [flat_map[(f, q)] for f, q in zip(df.flight, df.q)]
    return df


def flat_labels():
    m = {}
    for f in FLIGHTS:
        with open(os.path.join(REPO, 'results', 'labels', slug(f) + '.json')) as fh:
            lab = json.load(fh)
        for q, v in lab.items():
            pf = v.get('plane_frac')
            m[(f, int(q))] = pf is not None and pf >= 0.85
    return m


def own_boot(d, fl, seed=20261217, n_boot=1000):
    g = pd.DataFrame({'d': d, 'f': fl}).groupby('f')['d'].agg(['sum', 'count'])
    s, c = g['sum'].to_numpy(), g['count'].to_numpy(); k = len(s)
    idx = np.random.default_rng(seed).integers(0, k, (n_boot, k))
    bs = s[idx].sum(1) / c[idx].sum(1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main():
    pub, gen = published(); fm = flat_labels(); D = {p: load(p, fm) for p in PICKERS}
    lines, fails, tab = [], [], []
    for p in PICKERS:
        df = D[p]; v = df.rep5.dropna(); vf = df.loc[df.flat, 'rep5'].dropna()
        per_flight = df.groupby('flight').rep5.mean().mean()
        pv = pub[p]['rep5']; dlt = v.mean() - pv
        if abs(dlt) > TOL_MEAN or len(df) != pub[p]['n'] or int(df.flat.sum()) != pub[p]['n_flat']:
            fails.append(p)
        tab.append((p, len(df), len(v), pv, v.mean(), dlt, int(df.flat.sum()), len(vf), vf.mean(), per_flight))
    a, b = D['sd'], D['dpp0.5']
    assert (a.flight.values == b.flight.values).all() and (a.q.values == b.q.values).all()
    ci = {}
    for name, m in (('all', np.ones(len(a), bool)), ('flat', a.flat.values)):
        ok = m & a.rep5.notna().values & b.rep5.notna().values
        d = (a.rep5.values - b.rep5.values)[ok]; fl = a.flight.values[ok]; q = a.q.values[ok]
        ra = paired_ci(d, fl)                              # (a) flight blocks
        ra20 = paired_ci(d, block_ids(fl, q))              # repo default 20-frame blocks (info)
        rb = own_boot(d, fl)
        gap = max(abs(ra[1] - rb[1]), abs(ra[2] - rb[2]))
        if gap > TOL_GAP:
            fails.append('CI gap ' + name)
        ci[name] = (int(ok.sum()), ra, rb, gap, ra20)
    verdict = 'FAIL' if fails else 'PASS'
    L = ['%s: rep5 column second-method recompute (raco K100 same lg, 31 flights) %s' % (verdict, ('- ' + ', '.join(fails)) if fails else ''),
         '', 'Published = git HEAD results/leaderboard.json (generated %s). Kill: |mean diff| > %.4f or CI gap > %.4f.' % (gen, TOL_MEAN, TOL_GAP), '',
         '| picker | n rows | n rep5 | published | recomputed all | diff | n flat | n flat rep5 | recomputed flat | per-flight mean (info) |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for t in tab:
        L.append('| %s | %d | %d | %.4f | %.5f | %+.5f | %d | %d | %.5f | %.5f |' % t)
    L += ['', 'Paired sd - dpp0.5 rep5 (pairs with both rep5), 1000 boots, 95 % percentile CI:', '',
          '| bin | n pairs | diff | (a) repo paired_ci, flight blocks, seed 0 | (b) own flight resample, seed 20261217 | max endpoint gap | repo 20-frame blocks (info) |',
          '|---|---|---|---|---|---|---|']
    for name, (n, ra, rb, gap, ra20) in ci.items():
        L.append('| %s | %d | %+.5f | [%+.5f, %+.5f] | [%+.5f, %+.5f] | %.5f | [%+.5f, %+.5f] |' % (name, n, ra[0], ra[1], ra[2], rb[1], rb[2], gap, ra20[1], ra20[2]))
    L += ['', 'Method notes:',
          '- Board definition (kpbench/leaderboard.py): mean over all frames pooled across flights, rep5 None dropped; no flat rep5 on the board (flat column here is new, plane_frac >= 0.85, None = not flat).',
          '- Method 2: own pandas loading of the 31 run files (FLIGHTS x slug, as tools/t65_frontier.py), own label read, own mean; no leaderboard/audit code used.',
          '- (a) kpbench.rep5_paired.paired_ci called read-only with flight ids as blocks; (b) independent numpy bootstrap over flights, different seed. Both: ratio of summed diffs over summed counts per resample.',
          '- Per-flight mean column = mean of 31 flight means, shown only to confirm the board pools frames.',
          '- Side finding: in these run files row column 0 (flight) is 0, not the flight id; flight taken from the file-level field. kpbench/leaderboard.py builds its fail-% bootstrap blocks from r[0], so its blocks pool the same 20-frame window across flights (affects board fail CIs only, not rep5 means).',
          '- Tool: tools/rep5_column_check.py.']
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()

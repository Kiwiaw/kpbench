"""Second-method recompute of K400 flat rep5, dpp0.5 vs cube0.5, FRESH-1 (SUB2, dispatch 2026-11-29). [P] check of a [P] number.

  python tools/rep5_k400_second.py [--out results/audit/2026-11-29_rep5_k400_second_method.md]

Independent of tools/rep5_k400_perflight.py: no kpbench / tools imports, rows read line by line here, rep5 taken by its
position counted from the row END (row[-2]; the first script uses row[8]), frames joined through a dict keyed (flight, query),
means as exact fractions of the 2-decimal row values (math.fsum, no numpy). Reference = results/sub3/rep5_k400_perflight_2026-11-27.md
(0.3518 vs 0.2455, n 2063, 13/13 flights). PASS = pooled means and every per-flight mean equal to 4 decimals, n equal, 13/13.
Toy: rep5 rows 0.50 and 0.30 vs 0.20 and 0.40 -> means 0.4000 vs 0.3000, diff +0.1000.
"""
import argparse, gzip, json, math, os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
A, B = 'raco_dpp0.5_K400_same_lg_g-cube0.5-fresh-K400', 'raco_cube0.5_K400_same_lg_g-cube0.5-fresh-K400'
REF = os.path.join(ROOT, 'results', 'sub3', 'rep5_k400_perflight_2026-11-27.md')


def load(run):
    out = {}; d = os.path.join(ROOT, 'results', 'runs', run)
    for fn in os.listdir(d):
        if fn.endswith('.json.gz'):
            with gzip.open(os.path.join(d, fn), 'rt') as fh:
                for r in json.load(fh)['rows']:
                    assert len(r) == 10, (fn, len(r))
                    out[(fn[:-len('.json.gz')], int(r[1]))] = r[-2]
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'audit', '2026-11-29_rep5_k400_second_method.md')); a = ap.parse_args()
    X, Y = load(A), load(B); labs = {}; per = {}
    for key in X:
        f, q = key
        if f not in labs:
            labs[f] = json.load(open(os.path.join(ROOT, 'results', 'labels', f + '.json')))
        pf = labs[f].get(str(q), {}).get('plane_frac')
        if pf is not None and pf >= 0.85 and X[key] is not None and Y.get(key) is not None:
            per.setdefault(f, []).append((X[key], Y[key]))
    n = sum(len(v) for v in per.values()); mx = math.fsum(x for v in per.values() for x, _ in v) / n; my = math.fsum(y for v in per.values() for _, y in v) / n
    txt = open(REF, encoding='utf-8').read()
    ref = {m.group(1): (int(m.group(2)), m.group(3), m.group(4)) for m in re.finditer(r'\| (\S+_P\d+) \| (\d+) \| ([\d.]+) \| ([\d.]+) \|', txt)}
    pm = re.search(r'Pooled: dpp0.5 ([\d.]+) vs cube0.5 ([\d.]+)', txt); nref = int(re.search(r'n (\d+) over', txt).group(1))
    L = ['# K400 flat rep5, dpp0.5 vs cube0.5, FRESH-1: second method (SUB2, 2026-11-29) [P]', '',
         'Script: tools/rep5_k400_second.py (own reader, rep5 = row[-2], dict join, exact sums; shares no code with tools/rep5_k400_perflight.py).',
         'Runs: %s vs %s. Reference: results/sub3/rep5_k400_perflight_2026-11-27.md.' % (A, B), '',
         '| flight | n here | n ref | dpp0.5 here | ref | cube0.5 here | ref | diff here | match |', '|---|---|---|---|---|---|---|---|---|']
    bad = 0; pos = 0
    for f in sorted(per):
        v = per[f]; fx = math.fsum(x for x, _ in v) / len(v); fy = math.fsum(y for _, y in v) / len(v); r = ref.get(f, (0, '', ''))
        ok = r[0] == len(v) and '%.4f' % fx == r[1] and '%.4f' % fy == r[2]; bad += not ok; pos += fx > fy
        L.append('| %s | %d | %d | %.4f | %s | %.4f | %s | %+.4f | %s |' % (f, len(v), r[0], fx, r[1], fy, r[2], fx - fy, 'yes' if ok else 'NO'))
    okp = n == nref and '%.4f' % mx == pm.group(1) and '%.4f' % my == pm.group(2) and set(per) == set(ref)
    L += ['', 'Pooled here: dpp0.5 %.4f vs cube0.5 %.4f, diff %+.4f, n %d over %d flights (reference %s vs %s, n %d).' % (mx, my, mx - my, n, len(per), pm.group(1), pm.group(2), nref),
          'Flights dpp0.5 higher: %d of %d. Per-flight rows matching the reference to 4 decimals: %d of %d.' % (pos, len(per), len(per) - bad, len(per)), '',
          'Verdict: %s' % ('PASS: 0.3518 / 0.2455, n 2063 and 13/13 reproduced by a second code path -> the pooled rep5 values are checked by 2 methods (the intervals were not recomputed here). Scope: aggregation only; both scripts read the bench rep5 column, so the per-frame rep5 value itself is not re-derived.' if okp and not bad and pos == len(per) == 13 else 'FAIL -> dispatch kill: rep5 line removed from the text')]
    open(a.out, 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L[-4:]))


if __name__ == '__main__':
    main()

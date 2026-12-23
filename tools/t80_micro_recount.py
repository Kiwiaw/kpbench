"""SUB2 second-method recount of the T80 MICRO screens and of the rep5 n gap on the board (T97, 23 Dec 2026).
Pure python on the saved per-query rows (json + gzip only): no kpbench import, no numpy, not the T80 code path.
  python tools/t80_micro_recount.py            -> prints the two tables as markdown
Fail rule (board rule): no pose, position error > 25 cm or rotation error > 2 deg."""
import os, sys, json, gzip, glob

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MICRO = os.path.join(REPO, 'results', 'eval', 'micro')
RUNS = os.path.join(REPO, 'results', 'runs')

# (row file stem, flat fails of 393 and rep5 as published in results/sub3/t80_noise_micro_2026-12-21.md / -22.md)
PUBLISHED = [('raco_dpp0.5_K100_lg', 90, 0.3590), ('raco_nz0.02+dpp0.5_K100_lg', 92, None), ('raco_nz0.05+dpp0.5_K100_lg', 97, 0.3638),
             ('raco_nz0.1+dpp0.5_K100_lg', 99, None), ('raco_nz0.05f+dpp0.5_K100_lg', 91, 0.3589),
             ('raco_nz0.05b+dpp0.5_K100_lg', 89, 0.3589), ('raco_nz0.05s1+dpp0.5_K100_lg', 100, 0.3637),
             ('raco_nz0.05s2+dpp0.5_K100_lg', 92, 0.3646), ('raco_nz0.05s3+dpp0.5_K100_lg', 101, 0.3640),
             ('raco_nz0.05s4+dpp0.5_K100_lg', 91, 0.3631), ('raco_nz0.05s5+dpp0.5_K100_lg', 92, 0.3640),
             ('raco_dpp2d120a1_K100_lg', 109, 0.2927), ('raco_grid_K100_lg', 115, 0.3031)]
BOARD = ['dpp0.5', 'cube0.5', 'grid', 'sd']


def failed(err, rot):
    return err is None or err > 25 or rot is None or rot > 2


def micro():
    """recount flat fails and mean rep5 of every MICRO row file; returns (lines, n mismatches)"""
    out, bad = ['| rows | n | flat | flat fails (published) | rep5 mean, 4 dp (published) | rep5 n | match |', '|---|---|---|---|---|---|---|'], 0
    for stem, pf, pr in PUBLISHED:
        fn = os.path.join(MICRO, stem + '.json.gz')
        if not os.path.exists(fn):
            out.append('| %s | MISSING | | | | | NOT EVALUABLE |' % stem); bad += 1; continue
        d = json.load(gzip.open(fn, 'rt')); c = d['cols']; ie, ir, i5 = c.index('err_cm'), c.index('rot_deg'), c.index('rep5')
        nf = sum(1 for r, fl in zip(d['rows'], d['flat']) if fl and failed(r[ie], r[ir]))
        reps = [r[i5] for r in d['rows'] if r[i5] is not None]; m = sum(reps) / len(reps)
        ok = nf == pf and (pr is None or abs(m - pr) < 0.00006)
        bad += not ok
        out.append('| %s | %d | %d | %d (%d) | %.4f (%s) | %d | %s |' % (stem, len(d['rows']), sum(d['flat']), nf, pf, m,
                                                                         '%.4f' % pr if pr is not None else 'not published', len(reps), 'PASS' if ok else 'FAIL'))
    return out, bad


def rep5_gap():
    """which board queries have no rep5 (lag-5 frame past the end of the flight, or no pick with depth), per picker and flight"""
    out, sets = [], {}
    for p in BOARD:
        miss, n, per = set(), 0, {}
        for fn in sorted(glob.glob(os.path.join(RUNS, 'raco_%s_K100_same_lg' % p, '*.json.gz'))):
            d = json.load(gzip.open(fn, 'rt')); rows = d['rows'] if isinstance(d, dict) else d
            fl = os.path.basename(fn)[:-8]
            for r in rows:
                n += 1
                if r[8] is None:                       # run row: col 7/8/9 = rep at lags 1/5/10
                    miss.add((fl, r[1])); per[fl] = per.get(fl, []) + [r[1]]
        sets[p] = (n, miss, per)
    return sets


if __name__ == '__main__':
    lines, bad = micro()
    print('\n'.join(lines)); print('\nMICRO recount: %d of %d rows match' % (len(PUBLISHED) - bad, len(PUBLISHED)))
    s = rep5_gap()
    for p, (n, miss, per) in s.items():
        print('%s: %d rows, rep5 missing %d, with rep5 %d, flights with a gap %d' % (p, n, len(miss), n - len(miss), len(per)))
    ref = s[BOARD[0]][1]
    print('same missing set for all pickers:', all(s[p][1] == ref for p in BOARD))
    print('per flight (dpp0.5): ' + '; '.join('%s %d (q %d-%d)' % (f, len(q), min(q), max(q)) for f, q in sorted(s[BOARD[0]][2].items())))
    sys.exit(1 if bad else 0)

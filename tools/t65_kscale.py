"""T65 K150/K200 board-row cost estimate from committed rows (laptop, no flight data needed).

python tools/t65_kscale.py [--out results/main/t65_kscale_2026-12-11.json]
Bytes: gzip JSON of index lists with the n_sel and n_inl of every stored query (indices drawn at random: an upper bound,
real sorted pick indices compress a little better), the layout run.py stores with --save-picks --save-inliers.
n_inl at K150/K200 = K100 n_inl x (K/100) (upper bound; the stored K400 rows give the measured ratio printed as a check).
GPU-h: queue expected_gpu_hours per arm (K100 FRESH 2.0, K200 FRESH 3.0, K400 FRESH 2.0-4.0) scaled 18571/13440 = [P], not sacct.
"""
import argparse, glob, gzip, io, json, os
import numpy as np

RUNS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'results', 'runs')


def gz_bytes(obj):
    b = io.BytesIO()
    with gzip.open(b, 'wt') as f:
        json.dump(obj, f)
    return len(b.getvalue())


def load(rid):
    rows, size = [], 0
    for fn in sorted(glob.glob(os.path.join(RUNS, rid, '*.json.gz'))):
        rows += json.load(gzip.open(fn, 'rt'))['rows']; size += os.path.getsize(fn)
    return rows, size


def extra_bytes(n_sel, n_inl, rng):
    """gz bytes of picks (indices < 4096) and inliers (indices into the picks) for the given counts."""
    picks = [sorted(rng.choice(4096, int(k), replace=False).tolist()) for k in n_sel]
    inl = [sorted(rng.choice(max(int(k), 1), min(int(i), int(k)), replace=False).tolist()) for k, i in zip(n_sel, n_inl)]
    return gz_bytes(picks), gz_bytes(inl)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results/main/t65_kscale_2026-12-11.json'); a = ap.parse_args()
    rng = np.random.default_rng(0); res = dict(rows={}, check={})
    for p in ('dpp0.5', 'grid', 'sd'):
        rows, size = load('raco_%s_K100_same_lg' % p); n = len(rows)
        sel = np.array([r[4] for r in rows], float); inl = np.array([r[6] or 0 for r in rows], float)
        for K in (100, 150, 200):
            s = np.minimum(np.round(sel * K / 100), K); i = np.minimum(np.round(inl * K / 100), s)
            bp, bi = extra_bytes(s, i, rng)
            res['rows']['%s_K%d' % (p, K)] = dict(n_queries=n, base_MB=round(size / 1e6, 3), picks_MB=round(bp / 1e6, 2),
                                                 inliers_MB=round(bi / 1e6, 2), total_MB=round((size + bp + bi) / 1e6, 2),
                                                 mean_n_sel=round(float(s.mean()), 1), mean_n_inl=round(float(i.mean()), 1))
    for p in ('dpp0.5', 'sd', 'cube0.5'):           # measured n_inl ratio K400 / K100 on the same FRESH-1 queries
        r4, _ = load('raco_%s_K400_same_lg_g-cube0.5-fresh-K400' % p)
        r1, _ = load('raco_%s_K100_same_lg_g-cube0.5-fresh' % p) if p != 'dpp0.5' else load('raco_dpp0.5_K100_same_lg_g-dpp0.317a1.6-fresh')
        if r4 and r1:
            res['check']['%s_inl_K400_over_K100' % p] = round(np.mean([x[6] or 0 for x in r4]) / max(np.mean([x[6] or 0 for x in r1]), 1e-9), 2)
    per_arm = {100: 2.0, 200: 3.0}; scale = 18571 / 13440
    gh = {K: round(scale * (per_arm[100] + (per_arm[200] - per_arm[100]) * (K - 100) / 100), 2) for K in (150, 200)}
    res['gpu_h_per_arm_board'] = gh
    res['gpu_h_3_pickers'] = {'K150': round(3 * gh[150], 1), 'K200': round(3 * gh[200], 1), 'K150+K200': round(3 * (gh[150] + gh[200]), 1)}
    res['MB_3_pickers'] = {K: round(sum(v['total_MB'] for k, v in res['rows'].items() if k.endswith('_K%d' % K)), 1) for K in (150, 200)}
    print(json.dumps(res, indent=1)); json.dump(res, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()

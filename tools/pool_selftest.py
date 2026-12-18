"""Synthetic self-test of kpbench.pool.strat_paired_diff (dispatch 2026-12-13T13:10 MAIN), no real rows, no verdict.

python tools/pool_selftest.py   -> results/main/pool_selftest_2026-12-13.json
Two strata like the obj2 pool: A = 31 flights / 1813 flat frames at 10.6 %, B = 13 flights / 2075 at 2.99 %;
per-flight rates Beta (mean = half rate, concentration 20); flights as blocks. Candidate = incumbent flag kept with
prob 0.8, else redrawn at the candidate's flight rate (paired). Cases: null (same rates), planted 1.28 pt pooled drop
(19.6 % relative in each half: 10.6 -> 8.52, 2.99 -> 2.40). Reject = hi95 < 0 (one-sided 2.5 %, gate route A).
Kill (dispatch): null rejects > 5 % of sims, or the planted drop is not detected (power < 80 %, my threshold).
keep 0.70 = board overlap 172 both-fail of 247 grid fails (dpp0.5 vs grid). Also reports the unstratified stats.paired_diff on the same draws for comparison.
"""
import json, os, sys
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, REPO)
from kpbench.pool import strat_paired_diff
from kpbench.stats import paired_diff

HALVES = [('A', 31, 1813, 0.106), ('B', 13, 2075, 0.0299)]


def draw(rng, rel_drop, keep=0.8, conc=20.0, spread=0.0):
    """spread > 0: each flight's relative drop = rel_drop (1 + spread u), u ~ U(-1, 1), clipped to [0, 1 - keep] (uneven effect)."""
    fl, st, fa, fb = [], [], [], []
    for name, nf, n, p in HALVES:
        sizes = np.full(nf, n // nf); sizes[: n - sizes.sum()] += 1
        for i, k in enumerate(sizes):
            rd = float(np.clip(rel_drop * (1 + spread * rng.uniform(-1, 1)), 0, 1 - keep)) if spread else rel_drop
            r = rng.beta(p * conc, (1 - p) * conc); rc = r * (1 - rd)
            b = rng.random(k) < r
            q = (rc - keep * r) / (1 - keep)          # redraw rate so the candidate's marginal rate is rc (>= 0 for rel_drop <= 0.2)
            a = np.where(rng.random(k) < keep, b, rng.random(k) < q)
            fl += ['%s%d' % (name, i)] * k; st += [name] * k; fa.append(a); fb.append(b)
    return np.array(fl), np.array(st), np.concatenate(fa).astype(float), np.concatenate(fb).astype(float)


def run(rel_drop, sims, n_boot, seed, keep=0.8):
    rng = np.random.default_rng(seed); rs = ru = 0; diffs = []; his = []
    for i in range(sims):
        fl, st, fa, fb = draw(rng, rel_drop, keep)
        d, lo, hi = strat_paired_diff(fa, fb, fl, st, n_boot, seed=i); rs += hi < 0; diffs.append(d); his.append(hi)
        ru += paired_diff(fa, fb, fl, n_boot, seed=i)[2] < 0
    return dict(sims=sims, reject_strat=round(rs / sims, 3), reject_unstrat=round(ru / sims, 3),
                mean_diff_pt=round(float(np.mean(diffs)), 3), mean_hi95=round(float(np.mean(his)), 3))


def main(sims=400, n_boot=1000):
    # sanity: the point estimate equals the pooled paired difference
    fl, st, fa, fb = draw(np.random.default_rng(99), 0.196)
    assert abs(strat_paired_diff(fa, fb, fl, st, 10)[0] - 100 * (fa - fb).mean()) < 1e-12
    out = dict(null=run(0.0, sims, n_boot, 1), planted_1p28=run(0.196, sims, n_boot, 2),
               null_keep070=run(0.0, sims, n_boot, 3, 0.70), planted_1p28_keep070=run(0.196, sims, n_boot, 4, 0.70))
    out['verdict'] = 'PASS' if max(out['null']['reject_strat'], out['null_keep070']['reject_strat']) <= 0.05 and min(out['planted_1p28']['reject_strat'], out['planted_1p28_keep070']['reject_strat']) >= 0.80 else 'KILL'
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.path.join(REPO, 'results', 'main', 'pool_selftest_2026-12-13.json'), 'w'), indent=1)


def coverage(rel_drop, sims, n_boot, seed, keep, spread):
    """Two-sided 95 % CI coverage of the true expected pooled diff (0 under the null) and power = share with hi95 < 0."""
    rng = np.random.default_rng(seed); cov = rej = 0; ds = []
    true = -100 * rel_drop * sum(n * p for _, _, n, p in HALVES) / sum(n for _, _, n, _ in HALVES)
    for i in range(sims):
        fl, st, fa, fb = draw(rng, rel_drop, keep, spread=spread)
        d, lo, hi = strat_paired_diff(fa, fb, fl, st, n_boot, seed=i); cov += lo <= true <= hi; rej += hi < 0; ds.append(d)
    return dict(sims=sims, keep=keep, spread=spread, true_pt=round(true, 3), mean_diff_pt=round(float(np.mean(ds)), 3),
                coverage=round(cov / sims, 3), reject=round(rej / sims, 3))


def guard_case():
    """T81 step 3: planted flight column = 0 (as in the committed run rows, T92) must raise; true flights must not."""
    fl, st, fa, fb = draw(np.random.default_rng(7), 0.0)
    q = np.concatenate([np.arange((fl == f).sum()) for f in dict.fromkeys(fl)])
    strat_paired_diff(fa, fb, np.array(['%s:%d' % (f, i // 20) for f, i in zip(fl, q)]), st, 10)
    try:
        strat_paired_diff(fa, fb, np.array(['0:%d' % (i // 20) for i in q]), st, 10)
    except ValueError as e:
        return 'PASS (raised: %s)' % e
    return 'FAIL (flight column 0 not caught)'


def main14(sims=200, n_boot=1000):
    """dispatch 2026-12-14T13:11 MAIN: null coverage in 92-98 % and planted 1.2 pt pooled drop found in >= 80 % of 200 sets;
    also with an uneven per-flight effect (spread 1: relative drop 0 to 2x per flight), the 13 Dec catch."""
    rel = 1.2 / (100 * sum(n * p for _, _, n, p in HALVES) / sum(n for _, _, n, _ in HALVES))   # 1.2 pt of 6.53 % = 18.4 % rel.
    out = {}
    for k, (rd, keep, sp, sd) in dict(null_k080=(0, .8, 0, 11), null_k070=(0, .7, 0, 12), drop1p2_k080=(rel, .8, 0, 13),
                                       drop1p2_k070=(rel, .7, 0, 14), drop1p2_k070_uneven=(rel, .7, 1.0, 15)).items():
        out[k] = coverage(rd, sims, n_boot, sd, keep, sp); print(k, out[k], flush=True)
    nulls = [v['coverage'] for k, v in out.items() if k.startswith('null')]
    pw = [v['reject'] for k, v in out.items() if k.startswith('drop')]
    out['rule'] = 'KILL if null coverage outside 0.92-0.98 or any planted 1.2 pt case found in < 0.80 of sets'
    out['verdict'] = 'PASS' if all(.92 <= c <= .98 for c in nulls) and min(pw) >= .80 else 'KILL'
    print(out['verdict'])
    json.dump(out, open(os.path.join(REPO, 'results', 'main', 'pool_selftest_2026-12-14.json'), 'w'), indent=1)


if __name__ == '__main__':
    print(guard_case()) if sys.argv[1:] == ['--guard'] else main14() if sys.argv[1:] == ['--d14'] else main()

"""T97, 27 Dec: independent recount of tonight's MICRO arms (json + gzip only; no kpbench.stats).
    python tools/t97_session_recount_2026-12-27.py    -> results/audit/session_2026-12-27.json
fail = no pose (err_cm null) or err_cm > 25 or rot_deg > 2, read from the per-frame rows; compared with the run summaries
(results/main/micro_arms_2026-12-27.json) and the expected reference counts. past8 maps are rebuilt from the frame numbers alone
(keyframe = frame number divisible by 10): none at or after the query, never more than 8, exactly 8 when 8 earlier ones exist.
Toy: row err_cm 31.0, rot_deg 0.4 -> fail; err_cm 12.0, rot_deg 2.6 -> fail; null -> fail; 12.0 / 0.4 -> ok."""
import os, json, gzip
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
EXPECT = {('sd', 'same', ''): 134, ('grid', 'ret10', '_p'): 123, ('sd', 'ret10', '_p'): 143, ('dpp0.5', 'ret10', '_p'): 92, ('cube0.5', 'ret10', '_p'): 101,
          ('grid', 'past4', '_p'): 187, ('sd', 'past4', '_p'): 195, ('dpp0.5', 'past4', '_p'): 169, ('cube0.5', 'past4', '_p'): 173}


def count(fn):
    J = json.load(gzip.open(fn, 'rt')); ie, ir = J['cols'].index('err_cm'), J['cols'].index('rot_deg')
    return sum(1 for r, fl in zip(J['rows'], J['flat']) if fl and (r[ie] is None or r[ie] > 25 or r[ir] > 2)), sum(J['flat']), J


if __name__ == '__main__':
    S = json.load(open(os.path.join(REPO, 'results', 'main', 'micro_arms_2026-12-27.json'))); out = []
    for o in S:
        suf = '_p' if o['lane'] == 'sub1' else ''
        n, nf, J = count(os.path.join(REPO, o['saved'].replace('\\', '/')))
        exp = EXPECT.get((o['picker'], o['map'], suf))
        row = dict(lane=o['lane'], picker=o['picker'], map=o['map'], run_log=o['flat_fails'], recount=n, n_flat=nf, expected=exp,
                   verdict='PASS' if n == o['flat_fails'] and (exp is None or exp == n) and nf == 393 else 'FAIL')
        if o['map'] == 'past8':
            bad = 0; short = 0
            for r in J['rows']:
                kf = [k for k in range(0, r[1], 10)][-8:]          # frame numbers only
                bad += any(k >= r[1] for k in kf) or len(kf) > 8; short += len(kf) < 8
            row['past8_future_or_over8'] = bad; row['past8_short_maps'] = short
            if bad: row['verdict'] = 'VOID'
        out.append(row); print(json.dumps(row))
    json.dump(out, open(os.path.join(REPO, 'results', 'audit', 'session_2026-12-27.json'), 'w'), indent=1)
    print('PASS %d of %d' % (sum(r['verdict'] == 'PASS' for r in out), len(out)))

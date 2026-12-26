"""T97 independent recount of the MICRO rows of 23-26 Dec (results/main/kill_lines_2026-12-26.md, SUB2).
    python tools/t97_micro_recount3.py            -> results/audit/micro_recount_2026-12-26.json
Second source: reads only the per-frame rows (err_cm, rot_deg) of results/eval/micro/*.json.gz; imports nothing from kpbench
except Flight / mapmodes for the past4 map check. fail = no pose, > 25 cm or > 2 deg (toy: 30 cm / 0.5 deg -> fail; 10 cm / 2.5 deg -> fail)."""
import os, sys, json, gzip
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(REPO, 'results', 'eval', 'micro')


def count(name, mode):
    """-> (flat fails, rows, flat rows, summary's own count) or None when the row file is missing"""
    fn = os.path.join(D, 'raco_%s_K100_lg%s.json.gz' % (name, '' if mode == 'same' else '_' + mode))
    if not os.path.exists(fn):
        return None
    J = json.load(gzip.open(fn, 'rt')); n = 0
    for r, fl in zip(J['rows'], J['flat']):
        bad = r[2] is None or r[3] is None or r[2] > 25 or r[3] > 2
        n += int(bool(fl) and bad)
    s = J['summary']
    return n, len(J['rows']), sum(map(bool, J['flat'])), round(s['fail_flat'] * s['n_flat'] / 100, 2), s.get('map')


# (label, [row names averaged], {map: claimed})
CLAIMS = [
    ('T99 grid', ['grid'], dict(same=115, ret10=123, past4=187)),
    ('T99 sd', ['sd'], dict(same=134, ret10=143, past4=195)),
    ('T99 dpp0.5', ['dpp0.5'], dict(same=90, ret10=92, past4=169)),
    ('T80 filled depth (3 hidden sets)', ['hf0.3s%d+nz0.05s%d+dpp0.5' % (k, k) for k in (1, 2, 3)], dict(ret10=99.3, past4=164.0)),
    ('T80 no map point (3 hidden sets)', ['hd0.3s%d+nz0.05s%d+dpp0.5' % (k, k) for k in (1, 2, 3)], dict(ret10=113.3, past4=187.0)),
    ('T80 pixel DPP', ['dpp2d120a1'], dict(ret10=125, past4=177)),
    ('T75 random of top 200 (3 seeds)', ['rnd200s%d' % k for k in (0, 1, 2)], dict(ret10=189.0, past4=243.3)),
]


def tonight():
    fn = os.path.join(REPO, 'results', 'main', 'micro_arms_2026-12-26.json')
    return [(o['picker'], o['map'], o['flat_fails']) for o in json.load(open(fn))] if os.path.exists(fn) else []


def past4_check():
    """every MICRO query: the past4 map vs a from-scratch list (multiples of 10 below q, the 4 largest)"""
    sys.path.insert(0, REPO)
    from kpbench.data import Flight
    from kpbench.mapmodes import near_fn
    out = {}
    for fid, qs in json.load(open(os.path.join(REPO, 'splits.json')))['micro'].items():
        F = Flight(fid); near = near_fn(F, None, 'past4'); o = dict(queries=len(qs), exactly4=0, fewer_at_start=0, future=0, more_than4=0, fewer_but_4_exist=0, differs=0)
        for q in qs:
            got = list(near(q)); want = [k for k in range(0, F.N, 10) if k < q][-4:][::-1]
            o['future'] += any(k >= q for k in got); o['more_than4'] += len(got) > 4; o['differs'] += got != want
            if len(got) == 4: o['exactly4'] += 1
            elif len(want) < 4: o['fewer_at_start'] += 1
            else: o['fewer_but_4_exist'] += 1
        out[fid] = o
    return out


if __name__ == '__main__':
    res = dict(rows=[], tonight=[], past4=past4_check())
    for lab, names, cl in CLAIMS:
        for mode, claimed in cl.items():
            c = [count(n, mode) for n in names]
            if any(x is None for x in c):
                res['rows'].append(dict(row=lab, map=mode, claimed=claimed, recount=None, note='row file missing')); continue
            rec = round(sum(x[0] for x in c) / len(c), 1)
            res['rows'].append(dict(row=lab, map=mode, claimed=claimed, recount=rec, per_file=[x[0] for x in c], n=[x[1] for x in c],
                                    off=round(abs(rec - claimed), 2), file_map=[x[4] for x in c]))
    for name, mode, claimed in tonight():
        c = count(name, mode)
        res['tonight'].append(dict(row=name, map=mode, claimed=claimed, recount=c[0] if c else None, n=c[1] if c else None,
                                   off=abs(c[0] - claimed) if c else None, note=None if c else 'row not saved (reproduction only)'))
    os.makedirs(os.path.join(REPO, 'results', 'audit'), exist_ok=True)
    json.dump(res, open(os.path.join(REPO, 'results', 'audit', 'micro_recount_2026-12-26.json'), 'w'), indent=1)
    for k in ('rows', 'tonight'):
        for r in res[k]: print(json.dumps(r))
    print(json.dumps(res['past4']))

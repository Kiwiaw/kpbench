"""SUB2 22 Dec: second-method recount of the 21 Dec oracle floor and the 22 Dec max-inlier switcher / leave-4-flights-out numbers.
Independent of tools/rep5_oracle_check.py and tools/maxinl_switcher.py: other source (results/runs/*.json.gz + results/labels, not the
J2 mirror), no kpbench import, plain python + random (own block bootstrap, so intervals agree only to bootstrap noise).
usage: python tools/audit_oracle_switcher.py <out.json>"""
import gzip, json, os, random, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
P = ['dpp0.5', 'cube0.5', 'grid', 'sd']; MICRO = {'oldtown/P001', 'hospital/P041'}; OUT4 = MICRO | {'oldtown/P007', 'hospital/P043'}
frames = []                                  # (flight, q, flat, {picker: (fail, n_inl)})
d0 = os.path.join(R, 'runs', 'raco_%s_K100_same_lg' % P[0])
for fn in sorted(f for f in os.listdir(d0) if f.endswith('.json.gz')):
    J = {p: json.load(gzip.open(os.path.join(R, 'runs', 'raco_%s_K100_same_lg' % p, fn), 'rt')) for p in P}
    fl = J[P[0]]['flight']; assert all(J[p]['flight'] == fl for p in P)
    lab = json.load(open(os.path.join(R, 'labels', fl.replace('/', '_') + '.json')))
    rows = {p: {r[1]: r for r in J[p]['rows']} for p in P}
    assert all(set(rows[p]) == set(rows[P[0]]) for p in P), fl
    for q in sorted(rows[P[0]]):
        x = {}
        for p in P:
            r = rows[p][q]; nopose = r[2] is None
            x[p] = (nopose or r[2] > 25 or r[3] > 2, -1 if nopose else r[6])
        frames.append((fl, q, (lab[str(q)]['plane_frac'] or 0) >= 0.85, x))
flat = [f for f in frames if f[2]]
def sw(x, members):                          # most inliers, first member wins ties
    best = members[0]
    for p in members[1:]:
        if x[p][1] > x[best][1]: best = p
    return x[best][0]
cnt = lambda S, g: sum(1 for f in S if g(f[3]))
res = dict(n_all=len(frames), n_flat=len(flat), flights=len({f[0] for f in frames}), flights_with_flat=len({f[0] for f in flat}))
res['marginal_flat'] = {p: cnt(flat, lambda x, p=p: x[p][0]) for p in P}
res['marginal_all'] = {p: cnt(frames, lambda x, p=p: x[p][0]) for p in P}
res['oracle'] = dict(all4=cnt(flat, lambda x: all(x[p][0] for p in P)), **{'dpp&' + p: cnt(flat, lambda x, p=p: x['dpp0.5'][0] and x[p][0]) for p in P[1:]})
resc = {}
for f in flat:
    if f[3]['dpp0.5'][0] and not all(f[3][p][0] for p in P): resc[f[0]] = resc.get(f[0], 0) + 1
top = sorted(resc.items(), key=lambda kv: -kv[1])
res['rescuable'] = dict(total=sum(resc.values()), top4=top[:4], top4_sum=sum(v for _, v in top[:4]), flights_at_0=res['flights'] - len(resc),
                        flights_at_0_with_flat=res['flights_with_flat'] - len(resc), in_micro=sum(v for k, v in resc.items() if k in MICRO))
for name, mem in (('pair', P[:2]), ('four', P)):
    res[name] = dict(flat=cnt(flat, lambda x: sw(x, mem)), all=cnt(frames, lambda x: sw(x, mem)),
                     flat_no_micro=sum(1 for f in flat if f[0] not in MICRO and sw(f[3], mem)))
res['dpp_flat_no_micro'] = sum(1 for f in flat if f[0] not in MICRO and f[3]['dpp0.5'][0])
def boot(S, nb=10000, seed=1):               # paired grid - dpp0.5, 20-frame blocks per flight
    B = {}
    for fl, q, _, x in S:
        b = B.setdefault((fl, q // 20), [0, 0]); b[0] += x['grid'][0] - x['dpp0.5'][0]; b[1] += 1
    B = list(B.values()); rng = random.Random(seed); out = []
    for _ in range(nb):
        s = n = 0
        for _ in B:
            d, c = B[rng.randrange(len(B))]; s += d; n += c
        out.append(100 * s / n)
    out.sort()
    return [round(100 * sum(b[0] for b in B) / sum(b[1] for b in B), 2), round(out[int(0.025 * nb)], 2), round(out[int(0.975 * nb) - 1], 2)]
rest = [f for f in flat if f[0] not in OUT4]
res['grid_minus_dpp'] = {'all': dict(n=len(flat), diff=boot(flat)),
                         'leave4': dict(n=len(rest), grid=cnt(rest, lambda x: x['grid'][0]), dpp=cnt(rest, lambda x: x['dpp0.5'][0]), diff=boot(rest))}
print(json.dumps(res, indent=1)); json.dump(res, open(sys.argv[1], 'w'), indent=1)

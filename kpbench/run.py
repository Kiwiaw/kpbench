"""Stage 3: run one configuration on flights and store rows.

  python -m kpbench.run --det raco --picker sd --K 100 --map same --flights all [--save-picks] [--tag x] [--force]

Run id = <det>_<picker>_K<K>_<map>_<matcher>[_<tag>]  (matcher nn | lg; --solver ippe appends -ippe to the tag, so it never shares files with the AP3P run). Output per flight: results/runs/<run_id>/<flight_slug>.json.gz
with {"rows": [...], "picks": {...}, "onplane": {q: [on-plane share of the picks, picks with depth, plane share of the fit set]}}
(R20, bench.onplane; with --save-picks a 4th entry holds the per-pick labels) and results/runs/<run_id>/meta.json (config, date, git commit).
--seed k (default 0 = every stored run): PnP RANSAC seed = order of the correspondences (cv2.setRNGSeed does not reach solvePnPRansac); k > 0 sets the tag to s<k> (or appends -s<k>), so a seeded run
never shares files with the seed-0 run. Flights already done are skipped unless --force. Export (kpbench.export) merges flights for the page.
"""
import re
import os, sys, json, gzip, time, subprocess, datetime
from .data import parse_flights, slug, KF, WIN, FLIGHTS
from .cache import REPO
from .bench import run_flight, COLS

RESULTS = os.environ.get('KPBENCH_RESULTS', os.path.join(REPO, 'results'))


def run_id(det, picker, K, mapmode, tag='', matcher='nn'):
    return '%s_%s_K%d_%s_%s%s' % (det, picker, K, mapmode, matcher, ('_' + tag) if tag else '')


def git_commit():
    try:
        return subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD'], cwd=REPO, stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return ''


def device_name(matcher):
    """host + LightGlue device: LightGlue output differs slightly between devices, so runs record where they were made"""
    import socket, platform
    dev = 'cpu'
    try:
        dev = [l.split(':', 1)[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')][0]
    except Exception:
        dev = platform.processor() or 'cpu'
    if matcher == 'lg':
        try:
            import torch
            if (os.environ.get('DEV') or ('cuda' if torch.cuda.is_available() else 'cpu')) == 'cuda':
                dev = torch.cuda.get_device_name(0)
        except Exception:
            pass
    return '%s/%s' % (socket.gethostname().split('.')[0], dev)


def flight_index(fid):
    """row column 0 (T92/T93): index in the 31 board flights, FRESH-1 flights 100 + index in splits_fresh.json, else 200 + crc.
    The flight file name stays the authority; this only keeps flights apart in the row column."""
    if fid in FLIGHTS:
        return FLIGHTS.index(fid)
    try:
        fr = json.load(open(os.path.join(REPO, 'splits_fresh.json')))['fresh']
        if fid in fr:
            return 100 + fr.index(fid)
    except (OSError, KeyError, ValueError):
        pass
    import zlib
    return 200 + zlib.crc32(fid.encode()) % 100000


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--det', required=True); ap.add_argument('--picker', required=True); ap.add_argument('--K', type=int, required=True)
    ap.add_argument('--map', default='same', help='same | dense | ret<k> (database = all keyframes, top-k by VLAD retrieval) | past<k> (the k newest keyframes before the query)'); ap.add_argument('--flights', default='all')
    ap.add_argument('--tag', default=''); ap.add_argument('--save-picks', action='store_true'); ap.add_argument('--save-inliers', action='store_true', help='with --save-picks: PnP inliers as pick indices (T59)'); ap.add_argument('--force', action='store_true')
    ap.add_argument('--workers', type=int, default=0); ap.add_argument('--notes', default='')
    ap.add_argument('--matcher', default='nn', choices=['nn', 'lg'], help='nn = mutual nearest neighbour, lg = LightGlue')
    ap.add_argument('--solver', default='ap3p', choices=['ap3p', 'ippe'], help='ippe = AP3P + planar hypothesis (R19)')
    ap.add_argument('--seed', type=int, default=0, help='PnP RANSAC seed (bench.PNP_SEED); k > 0 -> tag s<k>')
    a = ap.parse_args(argv)
    if a.seed:                                       # env for spawned workers, module value for this process and forked workers
        from . import bench
        os.environ['KPBENCH_PNP_SEED'] = str(a.seed); bench.PNP_SEED = a.seed
        if not re.search(r'(^|-)s%d$' % a.seed, a.tag):
            a.tag = (a.tag + '-' if a.tag else '') + 's%d' % a.seed
    if a.solver != 'ap3p':
        a.tag = (a.tag + '-' if a.tag else '') + a.solver
    assert a.map in ('same', 'dense') or re.fullmatch(r'(ret|past)[0-9]+', a.map), 'map must be same, dense, ret<k> or past<k>'
    rid = run_id(a.det, a.picker, a.K, a.map, a.tag, a.matcher); out = os.path.join(RESULTS, 'runs', rid); os.makedirs(out, exist_ok=True)
    meta_fn = os.path.join(out, 'meta.json')
    meta = json.load(open(meta_fn)) if os.path.isfile(meta_fn) else {}
    meta.update(id=rid, det=a.det, picker=a.picker, K=a.K, map=a.map, matcher=a.matcher, tag=a.tag, cols=COLS, solver=a.solver, seed=a.seed,
                protocol='C23: keyframes every %d, %s, %s, PnP AP3P-RANSAC%s 3 px 2000 it >= 6 inliers + LM refinement, camera-centre error' % (
                    KF, 'map = top-%s keyframes by VLAD retrieval over the whole flight' % a.map[3:] if a.map.startswith('ret') else 'map = keyframes within +-%d frames' % WIN,
                    'LightGlue per keyframe' if a.matcher == 'lg' else 'mutual NN', ' + IPPE planar hypothesis' if a.solver == 'ippe' else ''),
                has_picks=bool(a.save_picks) or meta.get('has_picks', False), has_inliers=bool(a.save_inliers) or meta.get('has_inliers', False), device=device_name(a.matcher))
    dev = meta['device']
    if a.notes:
        meta['notes'] = a.notes
    for fid in parse_flights(a.flights):
        fn = os.path.join(out, slug(fid) + '.json.gz')
        if os.path.isfile(fn) and not a.force:
            print('exists', fn); continue
        try:
            rows, picks, plane = run_flight(fid, a.det, a.picker, a.K, a.map, workers=a.workers or None, save_picks=a.save_picks, flight_index=flight_index(fid), matcher=a.matcher, solver=a.solver, save_inliers=a.save_inliers)
        except FileNotFoundError as e:
            print('skip', fid, e); continue
        json.dump(dict(flight=fid, rows=rows, picks=picks, device=dev, onplane=plane), gzip.open(fn, 'wt'))
        meta['date'] = datetime.datetime.now().isoformat(timespec='seconds'); meta['commit'] = git_commit()
        json.dump(meta, open(meta_fn, 'w'), indent=1)
    json.dump(meta, open(meta_fn, 'w'), indent=1)
    print('run', rid, 'stored in', out)


if __name__ == '__main__':
    main()

"""T73 R2 dump smoke (SUB3, 7 Dec): laptop, placeholder poses (as tools/inlier_smoke.py; no real MICRO poses on the laptop).

For dpp0.5 and grid at K100 (lg) on one MICRO flight: a plain run (stands in for the board rows) and the dump run
(--save-picks --save-inliers, tag t73r2) in a temp results dir; then tools/t73_r2.py --check: valid inlier field on every
query, n_inl and pose error equal to the plain run per query, coverage computable. Counts only; pose errors are meaningless.

  python tools/t73_r2_smoke.py [--flight hospital/P041]
"""
import argparse, json, os, subprocess, sys, tempfile, shutil
import numpy as np
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--flight', default='hospital/P041'); a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix='kpb_t73_'); sl = a.flight.replace('/', '_')
    N = len(np.load(os.path.join(REPO, 'cache', sl + '_raco.npz'))['n']); sys.path.insert(0, REPO)
    os.environ.update(KPBENCH_DATA=os.path.join(tmp, 'data'), KPBENCH_RESULTS=os.path.join(tmp, 'results'))
    from kpbench import data
    env, traj = a.flight.split('/'); fd = os.path.join(tmp, 'data', data.CANDIDATES[env][0].format(t=traj)); os.makedirs(os.path.join(fd, 'depth_left'))
    np.savetxt(os.path.join(fd, 'pose_left.txt'), np.tile([0, 0, 0, 0, 0, 0, 1.0], (N, 1)))
    for f in range(N):
        open(os.path.join(fd, 'depth_left', '%06d_left_depth.npy' % f), 'wb').close()
    ok = True; micro = set(json.load(open(os.path.join(REPO, 'splits.json')))['micro'][a.flight])
    try:
        for p in ('dpp0.5', 'grid'):
            for tag, fl in (('board', []), ('t73r2', ['--save-picks', '--save-inliers'])):
                r = subprocess.run([sys.executable, '-m', 'kpbench.run', '--det', 'raco', '--picker', p, '--K', '100', '--map', 'same',
                                    '--flights', a.flight, '--matcher', 'lg', '--tag', tag] + fl, cwd=REPO, capture_output=True, text=True)
                if r.returncode:
                    print('RUN FAILED', p, tag, r.stderr[-600:]); return print('t73 R2 smoke: FAIL')
            out = subprocess.run([sys.executable, 'tools/t73_r2.py', '--check', 'raco_%s_K100_same_lg_t73r2' % p, '--board', 'raco_%s_K100_same_lg_board' % p],
                                 cwd=REPO, capture_output=True, text=True).stdout.strip()
            print(out)
            import re
            m = re.search(r'(\d+) queries, valid inlier field (\d+)/\d+; .* n_inl equal (\d+)/(\d+), pose error equal (\d+)/(\d+)', out)
            ok &= bool(m) and len({m.group(i) for i in (1, 2, 3, 4, 5, 6)}) == 1
            if p == 'dpp0.5':                                   # coverage computable on the MICRO queries of this flight
                sys.path.insert(0, os.path.join(REPO, 'tools')); import t73_r2; t73_r2.RES = os.path.join(tmp, 'results')
                J = t73_r2.load('raco_dpp0.5_K100_same_lg_t73r2')[sl]; posed = {str(r[1]) for r in J['rows'] if r[2] is not None and r[6] >= 3}
                cov = [t73_r2.coverage(J, q) for q in J['onplane'] if int(q) in micro]
                fin = sum(np.isfinite(c) and 0 <= c <= 1 for c in cov); pos = sum(c > 0 for q, c in zip([q for q in J['onplane'] if int(q) in micro], cov) if q in posed)
                print('coverage on %d MICRO queries: in [0, 1] %d/%d, > 0 on posed (>= 3 inliers) %d/%d' %
                      (len(cov), fin, len(cov), pos, len([q for q in J['onplane'] if int(q) in micro and q in posed])))
                ok &= fin == len(cov)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('t73 R2 smoke (%s, %d frames, placeholder poses):' % (a.flight, N), 'PASS' if ok else 'FAIL')


if __name__ == '__main__':
    main()

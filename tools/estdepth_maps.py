"""T80 item B: write predicted depth maps for the ed<tag>+<picker> pickers (kpbench/estdepth.py).

  ESTDEPTH=da2s python tools/estdepth_maps.py --flights micro      # laptop smoke
  ESTDEPTH=da2s python tools/estdepth_maps.py --flights all        # Euler, before item B

Output: <flight dir>/estdepth_<tag>/<frame:06d>.npy, float16, full image size (H x W), metres; existing frames are skipped.
tag da2s = Depth Anything V2 metric outdoor small (ViT-S, Virtual KITTI head, max 80 m; tools/mono_depth.py load('v')),
input side 518, RGB image only. Env as mono_depth.py: DA2_DIR, DA2_CKPT, DEV.
"""
import argparse, json, os, sys, time
import cv2
import numpy as np
import torch
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, REPO); sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault('KPBENCH_MONO', os.path.join(REPO, 'cache', 'mono'))   # mono_depth.py reads it at import; unused here
from kpbench.data import Flight, parse_flights
import mono_depth

TAGS = {'da2s': 'v'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--flights', default='micro'); ap.add_argument('--tag', default=os.environ.get('ESTDEPTH', 'da2s'))
    a = ap.parse_args()
    fl = list(json.load(open(os.path.join(REPO, 'splits.json')))['micro']) if a.flights == 'micro' else parse_flights(a.flights)
    net = None
    for fid in fl:
        F = Flight(fid); d_out = os.path.join(F.dir, 'estdepth_' + a.tag); os.makedirs(d_out, exist_ok=True); t0 = time.time(); n = 0
        for f in range(F.N):
            fn = os.path.join(d_out, '%06d.npy' % f)
            if os.path.isfile(fn):
                continue
            net = net or mono_depth.load(TAGS[a.tag])
            with torch.no_grad():
                d = net.infer_image(cv2.imread(F.img_path(f)), 518)      # H x W metres, image size
            np.save(fn + '.tmp.npy', d.astype(np.float16)); os.replace(fn + '.tmp.npy', fn); n += 1
        print('%s %s: %d new maps of %d, %.0f s' % (fid, a.tag, n, F.N, time.time() - t0), flush=True)


if __name__ == '__main__':
    main()

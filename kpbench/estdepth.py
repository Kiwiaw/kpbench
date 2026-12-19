"""T80 item B: picker fed monocular predicted depth instead of the true z (picker string ed<tag>+<picker>).

Predicted depth maps live next to the flight data: <flight dir>/estdepth_<tag>/<frame:06d>.npy (H x W float, metres or any
positive scale), written beforehand by the depth model job (tools/estdepth_maps.py on Euler). Per frame the map is sampled at the
candidate pixels exactly as extract.py samples the true depth (nearest pixel), then scale-aligned to the true z by the median
ratio over candidates with depth (T80 addendum 16 Dec: only the relative error of the model remains). No-depth candidates
(z >= DEPTH_MAX, sky) stay no-depth. A missing map raises: a run never silently falls back to true depth.
tag 'gt' reads the true depth map instead (plumbing check: picks must equal the inner picker's)."""
import os
import numpy as np
from .data import DEPTH_MAX


def load_map(F, tag, q):
    if tag == 'gt':
        return F.depth(q)
    fn = os.path.join(F.dir, 'estdepth_' + tag, '%06d.npy' % q)
    if not os.path.isfile(fn):
        raise FileNotFoundError('estimated depth map missing: %s (run tools/estdepth_maps.py first)' % fn)
    return np.load(fn).astype(np.float64)


def aligned_depth(u, v, z, D):
    """sample D at (u, v) like extract.py, median-ratio align to z over candidates with depth -> z'"""
    H, W = D.shape
    zh = D[np.clip(np.rint(v).astype(int), 0, H - 1), np.clip(np.rint(u).astype(int), 0, W - 1)].astype(np.float32).astype(np.float64)
    ok = (z < DEPTH_MAX) & (zh > 0) & np.isfinite(zh)
    if not ok.any():
        return z
    s = np.median(z[ok] / zh[ok])
    top = np.nextafter(DEPTH_MAX, 0)
    return np.where(z < DEPTH_MAX, np.clip(np.where(ok, s * zh, z), 1e-3, top), z)


def pick_ed(tag, inner):
    """ed<tag>+<picker>: inner picker sees aligned predicted depth. Needs ctx=(Flight, Cands, frame) for the map path only
    (marked needs_past like nz, so evaluate allows it; reads no pose and no other frame: not an oracle)."""
    def f(u, v, s, z, K, ctx=None, de=None):
        kw = {}
        if getattr(inner, 'needs_ctx', False) or getattr(inner, 'needs_past', False): kw['ctx'] = ctx
        if getattr(inner, 'needs_desc', False): kw['de'] = de
        F, _, q = ctx
        return inner(u, v, s, aligned_depth(u, v, np.asarray(z, np.float64), load_map(F, tag, q)), K, **kw)
    f.needs_past = True
    f.needs_ctx = getattr(inner, 'needs_ctx', False); f.needs_desc = getattr(inner, 'needs_desc', False)
    return f

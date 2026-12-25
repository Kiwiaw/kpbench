"""Map modes: which keyframes a query is matched against (results/main/map_settings_2026-12-25.md).

  same       keyframes within +-WIN frames of the query (Flight.near; includes future frames; every result before 15 Dec 2026)
  past<k>    the k most recent keyframes BEFORE the query, no future frame; fewer near the start of a flight
             (toy: q = 57, k = 4 -> 50, 40, 30, 20; q = 17 -> 10, 0)
  ret<k>     top-k keyframes of the whole flight by image retrieval (bench.retrieval), no time information
"""
import re


def past_near(F, k):
    """-> function q -> the k keyframes with the largest index below q, newest first"""
    kfs = sorted(F.keyframes)
    def near(q):
        return [f for f in kfs if f < q][-k:][::-1]
    return near


def near_fn(F, C, mapmode='same'):
    """map mode -> function q -> list of keyframes; needs_all(mapmode) says whether every keyframe must carry map points"""
    m = re.fullmatch(r'past([0-9]+)', mapmode)
    if m:
        return past_near(F, int(m.group(1)))
    if re.fullmatch(r'ret([0-9]+)', mapmode):
        from .bench import retrieval
        return retrieval(C, F, mapmode)
    if mapmode != 'same':
        raise ValueError('map mode %r (same | past<k> | ret<k>)' % mapmode)
    return F.near


def needs_all(mapmode):
    return mapmode.startswith('ret')

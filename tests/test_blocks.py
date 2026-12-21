"""T93 regression: bootstrap blocks come from the true flight, never from row column 0 (T92 bug: column 0 is 0 in board rows)."""
import inspect
import numpy as np
from kpbench import stats, leaderboard


def test_block_ids_split_flights():
    b = stats.block_ids(['oldtown/P001'] * 3 + ['hospital/P041'] * 3, [0, 5, 25, 0, 5, 25])
    assert len(np.unique(b)) == 4                     # same query ids in two flights never share a block
    assert b[0] == b[1] and b[0] != b[3]


def test_leaderboard_blocks_use_file_flights():
    src = inspect.getsource(leaderboard)
    assert 'block_ids(fl,' in src                      # fl = flight per row from the file name
    assert 'r[0] for r in rows' not in src

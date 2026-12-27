"""Test of the exhaustive search."""

import sys
from pathlib import Path

import numpy as np

from interlocking import Puzzle

sys.path.append(str(Path(__file__).parents[1] / "scripts"))

from enumerate_two_pieces import is_connected  # noqa: E402


def test_is_connected():
    rng = np.random.default_rng(0)
    for density in np.linspace(0.05, 0.95, 400):
        cells = (rng.random(27) < density).astype(np.int64) - 1
        if cells.max() < 0:
            continue
        mask = sum(1 << n for n in np.flatnonzero(cells == 0).tolist())
        assert is_connected(mask) == Puzzle(cells.reshape((3, 3, 3), order="F")).is_connected()

"""Tests of the puzzles, assemblies, searches and files."""

import gzip
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

from interlocking import Puzzle, count_assemblies, search, solve
from interlocking.export import piece_mesh, write_burrtools, write_stl

DATA = Path(__file__).parents[1] / "data"
CATALOGUE = json.loads((DATA / "puzzles.json").read_text())
PUZZLES = [Puzzle.from_string(p["puzzle"], tuple(p["size"])) for p in CATALOGUE]


def test_string():
    text = "001 0.1 011  000 1.1 111  222 222 222"
    puzzle = Puzzle.from_string(text)
    assert puzzle.grid[2, 0, 0] == 1 and puzzle.grid[1, 1, 0] == -1
    assert str(puzzle) == text
    with pytest.raises(ValueError):
        Puzzle.from_string("0011", (3, 1, 1))


def test_catalogue():
    for entry, puzzle in zip(CATALOGUE, PUZZLES, strict=True):
        assert puzzle.is_connected()
        assert puzzle.is_printable() == entry["printable"]
        assert count_assemblies(puzzle) == 1


def test_count_assemblies():
    assert count_assemblies(Puzzle.from_string("00 11", (2, 2, 1))) == 1
    # Three pieces and a ball: the ball can be in four places.
    ball = "0000 0020 0020 2222  1111 01.0 1130 2111  2221 02.2 01.0 2221  2211 2222 0020 2221"
    assert count_assemblies(Puzzle.from_string(ball)) == 4


def test_search():
    ((seed, levels, puzzle),) = search((3, 3, 3), 2, seeds=range(1), n_steps=20_000)
    assert seed == 0 and levels == (2,)
    assert solve(puzzle).levels == levels
    assert puzzle.is_connected() and (np.delete(puzzle.cells, 13) >= 0).all()


def test_printable_search():
    options = {"n_steps": 5_000, "temperatures": (0.02, 0.02), "printable": True}
    for _, levels, puzzle in search((4, 4, 4), 4, seeds=range(5), **options):
        assert puzzle.is_printable()
        assert solve(puzzle).levels == levels


def test_mesh():
    """The surface is closed, and the volume is the right one."""
    cells = PUZZLES[1].piece(0)
    mesh = piece_mesh(cells, cell=10, gap=0.5)
    edges = Counter()
    for triangle in mesh.round(6).tolist():
        a, b, c = map(tuple, triangle)
        edges.update([(a, b), (b, c), (c, a)])
    assert set(edges.values()) == {1}
    assert all((b, a) in edges for a, b in edges)
    volume = np.linalg.det(mesh).sum() / 6
    assert 9.5**3 * len(cells) < volume < 10**3 * len(cells)
    exact = piece_mesh(np.array([[0, 0, 0]]), cell=10, gap=0.5)
    assert np.linalg.det(exact).sum() / 6 == pytest.approx(9.5**3)


def test_files(tmp_path):
    write_stl(PUZZLES[0], tmp_path / "puzzle.stl")
    data = (tmp_path / "puzzle.stl").read_bytes()
    assert len(data) == 84 + 50 * int.from_bytes(data[80:84], "little")
    write_burrtools(PUZZLES[0], tmp_path / "puzzle.xmpuzzle")
    text = gzip.decompress((tmp_path / "puzzle.xmpuzzle").read_bytes()).decode()
    assert text.count("<voxel") == PUZZLES[0].n_pieces + 1

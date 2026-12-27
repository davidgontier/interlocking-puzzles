"""Tests of the solver, against a naive one and against BurrTools."""

import csv
import itertools
import json
from collections import deque
from pathlib import Path

import numpy as np
import pytest

from interlocking import Puzzle, solve
from interlocking.solver import fast_levels, overlap_tables

DATA = Path(__file__).parents[1] / "data"
CATALOGUE = {p["name"]: p for p in json.loads((DATA / "puzzles.json").read_text())}


def load(name):
    entry = CATALOGUE[name]
    return Puzzle.from_string(entry["puzzle"], tuple(entry["size"]))


def naive_level(puzzle):
    """First level, with sets of cells and no table."""
    pieces = [set(map(tuple, puzzle.piece(k).tolist())) for k in range(puzzle.n_pieces)]
    n, far = len(pieces), 2 * max(puzzle.size)
    groups = [g for m in range(1, n) for g in itertools.combinations(range(n), m)]
    start = ((0, 0, 0),) * n
    depth, queue = {start: 0}, deque([start])
    while queue:
        state = queue.popleft()
        for group, axis, sign in itertools.product(groups, range(3), (-1, 1)):
            others = [k for k in range(n) if k not in group]
            still = {tuple(np.add(c, state[k]).tolist()) for k in others for c in pieces[k]}
            moving = [tuple(np.add(c, state[k]).tolist()) for k in group for c in pieces[k]]
            for distance in range(1, 3 * far):
                step = [0, 0, 0]
                step[axis] = sign * distance
                moved = {(x + step[0], y + step[1], z + step[2]) for x, y, z in moving}
                if moved & still:
                    break
                if distance == 3 * far - 1:
                    return depth[state] + 1
                if distance < far:
                    new = [tuple(np.add(p, step).tolist()) for p in state]
                    new = [new[k] if k in group else state[k] for k in range(n)]
                    new = tuple(tuple(np.subtract(p, new[0]).tolist()) for p in new)
                    if new not in depth:
                        depth[new] = depth[state] + 1
                        queue.append(new)
    return 0


@pytest.mark.parametrize("name", ["01-printable", "02-three-pieces"])
def test_naive_solver(name):
    puzzle = load(name)
    assert solve(puzzle).levels[0] == naive_level(puzzle)


@pytest.mark.parametrize("name", CATALOGUE)
def test_levels_of_the_catalogue(name):
    """Levels computed with BurrTools.

    BurrTools does not optimize the number of moves after the first separation, so it can
    find larger numbers there.
    """
    ours, burrtools = solve(load(name)).levels, CATALOGUE[name]["burrtools"]
    assert ours[0] == burrtools[0]
    assert ours <= tuple(burrtools)


@pytest.mark.parametrize("name", CATALOGUE)
def test_moves_are_valid(name):
    """Follow the solution: the pieces never overlap, and they are all separated."""
    puzzle = load(name)
    solution = solve(puzzle)
    pieces = [puzzle.piece(k) for k in range(puzzle.n_pieces)]
    apart = [{*range(puzzle.n_pieces)}]
    for move in solution.moves:
        for _ in range(abs(move.distance)):
            for k in move.pieces:
                pieces[k] = pieces[k].copy()
                pieces[k][:, move.axis] += np.sign(move.distance)
            for part in apart:
                cells = [tuple(c) for k in part for c in pieces[k].tolist()]
                assert len(cells) == len(set(cells))
        if move.leaves:
            part = next(part for part in apart if set(move.pieces) < part)
            apart.remove(part)
            apart += [set(move.pieces), part - set(move.pieces)]
    assert sorted(map(len, apart)) == [1] * puzzle.n_pieces
    assert len(solution.moves) == sum(solution.levels)


def test_fast_levels():
    with (DATA / "first_collection.csv").open() as file:
        for row in csv.DictReader(file):
            puzzle = Puzzle.from_string(row["puzzle"])
            size, n = np.array(puzzle.size), puzzle.n_pieces
            overlap = overlap_tables(puzzle.cells, size, n)
            start = np.zeros((n, 3), dtype=np.int64)
            fast = fast_levels(overlap, size, np.arange(n), start, 20_000)
            assert "-".join(map(str, fast)) == row["levels"]
            assert tuple(fast) == solve(puzzle).levels


def test_locked_pieces():
    """A piece inside a closed box."""
    assert solve(Puzzle.from_string("000 000 000  000 010 000  000 000 000")) is None


def test_locked_pair():
    """The pieces 1 and 2 leave together, but they are linked like two rings."""
    ring = "111 1.1 111"
    cells = np.full((5, 5, 5), -1)
    cells[0:3, 0:3, 1] = np.array([[1 if c == "1" else -1 for c in r] for r in ring.split()])
    cells[1, 1:4, 0:3] = np.where(cells[1, 1:4, 0:3] < 0, 2, cells[1, 1:4, 0:3])
    cells[1, 2, 1] = 1
    cells[1, 1, 0:3], cells[1, 3, 0:3] = 2, 2
    cells[1, 2, 0], cells[1, 2, 2] = 2, 2
    cells[4, 4, 4] = 0
    puzzle = Puzzle(cells)
    assert puzzle.is_connected()
    assert solve(puzzle) is None

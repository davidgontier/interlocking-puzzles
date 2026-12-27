"""Look for difficult puzzles, with simulated annealing.

We start from a trivial puzzle, and we change the piece of one cell at a time. We always
accept a change that does not decrease the score, and sometimes one that does.

For the puzzles which can be printed without support, we choose the printing direction of
each piece at the beginning: the pieces 0 and 1 are printed from the middle of the puzzle to
the top and to the bottom, and the pieces 2 and 3 to the right and to the left. All the
printable puzzles that we know have this structure. If the base of a piece was on a face of
the box, then this piece would leave in one move.
"""

from __future__ import annotations

from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from numba import njit

from .puzzle import Puzzle
from .solver import fast_levels, overlap_tables

MAX_STATES = 4_000  # for a puzzle met during the search
PRINTING_DIRECTIONS = (5, 4, 1, 0)  # up, down, right, left


def search(
    size: tuple[int, int, int],
    n_pieces: int,
    *,
    seeds: range,
    n_steps: int = 1_000_000,
    temperatures: tuple[float, float] = (1.0, 0.1),
    printable: bool = False,
    workers: int = 1,
) -> Iterator[tuple[int, tuple[int, ...], Puzzle]]:
    """Run one search for each seed, and yield (seed, levels, best puzzle).

    The visible cells are always filled. With `printable`, there are four pieces, which can
    be printed without support. In this case, it is better to run many short searches, with
    `n_steps=30_000` and `temperatures=(0.02, 0.02)`.
    """
    if n_pieces > 8:
        raise ValueError("at most 8 pieces")
    if printable and n_pieces != 4:
        raise ValueError("a printable puzzle must have 4 pieces")
    options = (np.array(size), n_pieces, n_steps, *temperatures, printable)
    tasks = [(seed, *options) for seed in seeds]
    if workers == 1:
        yield from map(_run, tasks)
    else:
        with ProcessPoolExecutor(workers) as pool:
            yield from pool.map(_run, tasks)


def _run(task):
    seed, size, *options = task
    cells, levels = _anneal(size, seed, *options)
    puzzle = Puzzle(cells.reshape(tuple(size), order="F"))
    return seed, tuple(map(int, levels)), puzzle


@njit
def _anneal(size, seed, n_pieces, n_steps, hot, cold, printable):
    np.random.seed(seed)  # noqa: NPY002 (the only random generator of Numba)
    cells = _printable_puzzle(size) if printable else _trivial_puzzle(size, n_pieces)
    levels = _levels(cells, size, n_pieces)
    score = _score(levels)
    best_cells, best_levels, best_score = cells.copy(), levels, score

    for step in range(n_steps):
        temperature = hot * (cold / hot) ** (step / n_steps)
        cell = np.random.randint(cells.size)  # noqa: NPY002
        interior = _is_interior(cell, size)
        old = cells[cell]
        new = np.random.randint(-1 if interior else 0, n_pieces)  # noqa: NPY002
        if new == old or (new >= 0 and not _touches(cells, size, cell, new)):
            continue

        cells[cell] = new
        valid = not printable or (
            _has_no_overhang(cells, size, old) and _has_no_overhang(cells, size, new)
        )
        valid = valid and (old < 0 or _is_connected(cells, size, old))
        if valid:
            levels = _levels(cells, size, n_pieces)
            new_score = _score(levels)
            loss = score - new_score
            valid = levels[0] > 0 and (
                loss <= 0 or np.random.random() < np.exp(-loss / temperature)  # noqa: NPY002
            )
        if not valid:
            cells[cell] = old
            continue
        score = new_score
        if score > best_score:
            best_cells, best_levels, best_score = cells.copy(), levels, score
    return best_cells, best_levels


@njit
def _levels(cells, size, n_pieces):
    overlap = overlap_tables(cells, size, n_pieces)
    start = np.zeros((n_pieces, 3), np.int64)
    return fast_levels(overlap, size, np.arange(n_pieces), start, MAX_STATES)


@njit(cache=True)
def _score(levels):
    """The first separation counts the most."""
    score, weight = 0.0, 1.0
    for level in levels:
        score += weight * level
        weight *= 0.3
    return score


@njit(cache=True)
def _trivial_puzzle(size, n_pieces):
    """The piece 0 fills the box, and the others are small cubes at the corners."""
    cells = np.zeros(size[0] * size[1] * size[2], np.int64)
    dx, dy, dz = size[0] - 1, size[0] * (size[1] - 1), size[0] * size[1] * (size[2] - 1)
    corners = (dz, dx + dy + dz, dx + dz, dy + dz, 0, dx + dy, dx)
    for k in range(1, n_pieces):
        cells[corners[k - 1]] = k
    return cells


@njit(cache=True)
def _is_interior(cell, size):
    x, y, z = cell % size[0], (cell // size[0]) % size[1], cell // (size[0] * size[1])
    return 0 < x < size[0] - 1 and 0 < y < size[1] - 1 and 0 < z < size[2] - 1


@njit(cache=True)
def _neighbours(cell, size):
    """The six neighbours of a cell, or -1 outside of the box."""
    x, y, z = cell % size[0], (cell // size[0]) % size[1], cell // (size[0] * size[1])
    layer = size[0] * size[1]
    return (
        cell - 1 if x > 0 else -1,
        cell + 1 if x < size[0] - 1 else -1,
        cell - size[0] if y > 0 else -1,
        cell + size[0] if y < size[1] - 1 else -1,
        cell - layer if z > 0 else -1,
        cell + layer if z < size[2] - 1 else -1,
    )


@njit(cache=True)
def _touches(cells, size, cell, piece):
    for other in _neighbours(cell, size):
        if other >= 0 and cells[other] == piece:
            return True
    return False


@njit(cache=True)
def _is_connected(cells, size, piece):
    """Whether the piece is in one part, and not empty."""
    first, total = -1, 0
    for cell in range(cells.size):
        if cells[cell] == piece:
            first, total = cell, total + 1
    if total == 0:
        return False
    seen = np.zeros(cells.size, np.bool_)
    stack = np.zeros(cells.size, np.int64)
    stack[0], seen[first] = first, True
    n_stack, n_seen = 1, 0
    while n_stack > 0:
        n_stack -= 1
        n_seen += 1
        for other in _neighbours(stack[n_stack], size):
            if other >= 0 and cells[other] == piece and not seen[other]:
                seen[other] = True
                stack[n_stack] = other
                n_stack += 1
    return n_seen == total


@njit(cache=True)
def _printable_puzzle(size):
    """Two halves, and two walls in the middle of each half."""
    cells = np.zeros(size[0] * size[1] * size[2], np.int64)
    for cell in range(cells.size):
        x, y, z = cell % size[0], (cell // size[0]) % size[1], cell // (size[0] * size[1])
        if z >= size[2] // 2:
            cells[cell] = 2 if y == size[1] // 2 and x > 0 else 0
        else:
            cells[cell] = 3 if y == size[1] // 2 - 1 and x < size[0] - 1 else 1
    return cells


@njit(cache=True)
def _has_no_overhang(cells, size, piece):
    """Whether the piece can be printed without support, in its direction."""
    if piece < 0:
        return True
    direction = PRINTING_DIRECTIONS[piece]
    axis, sign = direction // 2, 2 * (direction % 2) - 1
    stride = (1, size[0], size[0] * size[1])[axis]
    floor = 10**6
    for cell in range(cells.size):
        if cells[cell] == piece:
            floor = min(floor, sign * ((cell // stride) % size[axis]))
    for cell in range(cells.size):
        if cells[cell] == piece and sign * ((cell // stride) % size[axis]) > floor:
            if cells[cell - sign * stride] != piece:
                return False
    return True

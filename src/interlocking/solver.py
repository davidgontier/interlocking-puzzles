"""Shortest way to take a puzzle apart.

A state of the puzzle is given by the positions of its pieces. A move slides a group of
pieces in one of the six directions, by any distance. The pieces do not rotate. We look for
the shortest sequence of moves with a breadth-first search.

Two pieces overlap if and only if the difference of their positions belongs to a finite set.
We compute these sets once, for all the pairs of pieces. Then, a move is tested with a few
look-ups in a table.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numba import njit

from .puzzle import Puzzle

MAX_STATES = 50_000
MAX_EXITS = 64
DIRECTIONS = ("left", "right", "front", "back", "down", "up")


@dataclass(frozen=True)
class Move:
    """A move: the pieces slide in a direction, by a number of cells.

    When a group of pieces leaves the puzzle, `leaves` is true and `distance` is large enough
    to separate it from the others.
    """

    pieces: tuple[int, ...]
    axis: int
    distance: int
    leaves: bool

    def __str__(self) -> str:
        noun = "piece" if len(self.pieces) == 1 else "pieces"
        names = " and ".join(map(str, self.pieces))
        direction = DIRECTIONS[2 * self.axis + (self.distance > 0)]
        if self.leaves:
            return f"{noun} {names}: {direction}, and out"
        return f"{noun} {names}: {direction} by {abs(self.distance)}"


@dataclass(frozen=True)
class Solution:
    """The moves, and the number of moves for each separation.

    For instance, the levels (10, 4) mean that 10 moves are needed to separate the puzzle
    into two parts, and then 4 moves to separate the last two pieces.
    """

    levels: tuple[int, ...]
    moves: tuple[Move, ...]


def solve(puzzle: Puzzle) -> Solution | None:
    """Take the puzzle apart, or return None if this is impossible.

    Each separation is as short as possible. If there are several shortest ways, we take the
    one with the smallest number of moves for the second separation, and so on. The largest
    part is opened first.
    """
    overlap = overlap_tables(puzzle.cells, np.array(puzzle.size), puzzle.n_pieces)
    members = np.arange(puzzle.n_pieces)
    start = np.zeros((puzzle.n_pieces, 3), dtype=np.int64)
    return _solve(overlap, np.array(puzzle.size), members, start)


def _solve(overlap, size, members, start) -> Solution | None:
    if len(members) == 1:
        return Solution((), ())
    work = workspace(len(members), MAX_STATES)
    level, n_exits = first_separation(overlap, size, members, start, work)
    if level < 0:
        raise RuntimeError("too many states: increase MAX_STATES")
    if level == 0:
        return None

    best = None
    for state, group, direction in np.unique(work.exits[:n_exits], axis=0):
        inside = np.array([bool(group >> a & 1) for a in range(len(members))])
        position = np.zeros_like(start)
        position[members] = work.states[state]
        parts = (members[inside], members[~inside])
        rest = [_solve(overlap, size, part, position) for part in parts]
        if None in rest:
            return None  # this part cannot be opened, whatever we do
        rest.sort(key=lambda solution: (-len(solution.levels), solution.levels))
        levels = (level, *rest[0].levels, *rest[1].levels)
        if best is None or levels < best.levels:
            moves = _path(work, state, members)
            reach = int(np.ptp(work.states[state], axis=0).max() + size.max())
            sign = 1 if direction % 2 else -1
            out = Move(_group(members, group), int(direction // 2), sign * reach, True)
            best = Solution(levels, (*moves, out, *rest[0].moves, *rest[1].moves))
    return best


def _group(members, group) -> tuple[int, ...]:
    return tuple(int(m) for a, m in enumerate(members) if group >> a & 1)


def _path(work, state, members) -> list[Move]:
    moves = []
    while state > 0:
        group, axis, distance = work.moves[state]
        moves.append(Move(_group(members, group), int(axis), int(distance), False))
        state = work.parents[state]
    return moves[::-1]


# ------------------------------------------------------------------------------------------
# Compiled part
# ------------------------------------------------------------------------------------------


@njit(cache=True)
def overlap_tables(cells, size, n_pieces):
    """Table of the forbidden differences.

    `table[i, j, d + size - 1]` is true if the pieces i and j overlap when (position of i)
    minus (position of j) is d.
    """
    sx, sy, sz = size[0], size[1], size[2]
    table = np.zeros((n_pieces, n_pieces, 2 * sx - 1, 2 * sy - 1, 2 * sz - 1), np.bool_)
    for a in range(cells.size):
        i = cells[a]
        if i < 0:
            continue
        ax, ay, az = a % sx, (a // sx) % sy, a // (sx * sy)
        for b in range(cells.size):
            j = cells[b]
            if j < 0 or j == i:
                continue
            bx, by, bz = b % sx, (b // sx) % sy, b // (sx * sy)
            table[i, j, bx - ax + sx - 1, by - ay + sy - 1, bz - az + sz - 1] = True
    return table


@dataclass(frozen=True)
class _Workspace:
    states: np.ndarray
    depths: np.ndarray
    parents: np.ndarray
    moves: np.ndarray
    hashes: np.ndarray
    exits: np.ndarray

    def __iter__(self):
        return iter(
            (self.states, self.depths, self.parents, self.moves, self.hashes, self.exits)
        )


def workspace(n_members: int, max_states: int) -> _Workspace:
    """Arrays for the breadth-first search."""
    return _Workspace(*_arrays(n_members, max_states))


@njit(cache=True)
def _arrays(n_members, max_states):
    return (
        np.zeros((max_states, n_members, 3), np.int64),
        np.zeros(max_states, np.int64),
        np.zeros(max_states, np.int64),
        np.zeros((max_states, 3), np.int64),
        np.zeros(2 * max_states + 7, np.int64),
        np.zeros((MAX_EXITS, 3), np.int64),
    )


def first_separation(overlap, size, members, start, work) -> tuple[int, int]:
    """Breadth-first search, until a group of pieces can leave.

    Returns the number of moves (0 if the pieces are locked, -1 if there are too many states)
    and the number of exits. Each exit is a state, a group of pieces and a direction.
    """
    return _first_separation(overlap, size, members, start, *work)


@njit(cache=True)
def _first_separation(
    overlap, size, members, start, states, depths, parents, moves, hashes, exits
):
    m = len(members)
    hashes[:] = -1
    for a in range(m):
        states[0, a] = start[members[a]] - start[members[0]]
    depths[0] = 0
    _insert(states, hashes, 0)
    n_states, head, n_exits, level = 1, 0, 0, 0

    while head < n_states and (level == 0 or depths[head] < level):
        # The first piece never moves: only the relative positions matter.
        for group in range(2, 1 << m, 2):
            for direction in range(6):
                axis, sign = direction // 2, 2 * (direction % 2) - 1
                distance = 0
                while True:
                    distance += 1
                    free, out = _slide(
                        overlap, size, members, states[head], group, axis, sign * distance
                    )
                    if not free:
                        break
                    if out:
                        level = depths[head] + 1
                        if n_exits < len(exits):
                            exits[n_exits, 0] = head
                            exits[n_exits, 1] = group
                            exits[n_exits, 2] = direction
                            n_exits += 1
                        break
                    if level > 0:
                        continue
                    if n_states == len(states):
                        return -1, 0
                    states[n_states] = states[head]
                    for a in range(1, m):
                        if group >> a & 1:
                            states[n_states, a, axis] += sign * distance
                    if _insert(states, hashes, n_states):
                        depths[n_states] = depths[head] + 1
                        parents[n_states] = head
                        moves[n_states, 0] = group
                        moves[n_states, 1] = axis
                        moves[n_states, 2] = sign * distance
                        n_states += 1
        head += 1
    return level, n_exits


@njit(cache=True)
def _slide(overlap, size, members, state, group, axis, distance):
    """Move a group of pieces. Returns (no overlap, the group is outside)."""
    out = True
    for a in range(1, len(members)):
        if not group >> a & 1:
            continue
        for b in range(len(members)):
            if group >> b & 1:
                continue
            dx = state[a, 0] - state[b, 0]
            dy = state[a, 1] - state[b, 1]
            dz = state[a, 2] - state[b, 2]
            if axis == 0:
                dx += distance
                gap = dx
            elif axis == 1:
                dy += distance
                gap = dy
            else:
                dz += distance
                gap = dz
            if (gap if distance > 0 else -gap) < size[axis]:
                out = False
            if (
                abs(dx) < size[0]
                and abs(dy) < size[1]
                and abs(dz) < size[2]
                and overlap[
                    members[a], members[b], dx + size[0] - 1, dy + size[1] - 1, dz + size[2] - 1
                ]
            ):
                return False, False
    return True, out


@njit(cache=True)
def _insert(states, hashes, n):
    """Add the state n to the hash table. Returns False if it was already there."""
    key = 0
    for a in range(1, states.shape[1]):
        for x in range(3):
            key = (131 * key + states[n, a, x] + 64) % len(hashes)
    while hashes[key] >= 0:
        same = True
        for a in range(1, states.shape[1]):
            for x in range(3):
                if states[hashes[key], a, x] != states[n, a, x]:
                    same = False
        if same:
            return False
        key = (key + 1) % len(hashes)
    hashes[key] = n
    return True


@njit
def fast_levels(overlap, size, members, start, max_states):
    """The levels of `solve`, without the moves. Returns zeros if there is no solution."""
    m = len(members)
    best = np.zeros(m - 1, np.int64)
    states, depths, parents, moves, hashes, exits = _arrays(m, max_states)
    level, n_exits = _first_separation(
        overlap, size, members, start, states, depths, parents, moves, hashes, exits
    )
    if level <= 0:
        return best
    if m == 2:
        best[0] = level
        return best
    levels = np.zeros(m - 1, np.int64)
    levels[0] = level
    for e in range(n_exits):
        state, group = exits[e, 0], exits[e, 1]
        if e > 0 and state == exits[e - 1, 0] and group == exits[e - 1, 1]:
            continue
        position = np.zeros_like(start)
        for a in range(m):
            position[members[a]] = states[state, a]
        inside = np.zeros(m, np.bool_)
        for a in range(m):
            inside[a] = group >> a & 1
        rest1, rest2 = np.zeros(0, np.int64), np.zeros(0, np.int64)
        if inside.sum() > 1:
            rest1 = fast_levels(overlap, size, members[inside], position, max_states)
        if (~inside).sum() > 1:
            rest2 = fast_levels(overlap, size, members[~inside], position, max_states)
        if (len(rest1) and rest1[0] == 0) or (len(rest2) and rest2[0] == 0):
            return np.zeros(m - 1, np.int64)
        if len(rest1) < len(rest2) or (len(rest1) == len(rest2) and _smaller(rest2, rest1)):
            rest1, rest2 = rest2, rest1
        levels[1 : 1 + len(rest1)] = rest1
        levels[1 + len(rest1) :] = rest2
        if best[0] == 0 or _smaller(levels, best):
            best[:] = levels
    return best


@njit(cache=True)
def _smaller(u, v):
    for a, b in zip(u, v):  # noqa: B905
        if a != b:
            return a < b
    return False

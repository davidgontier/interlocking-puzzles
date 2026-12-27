"""A puzzle: which piece is in each cell of a box."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import numpy as np

NEIGHBOURS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


@dataclass(frozen=True)
class Puzzle:
    """An assembled puzzle.

    `grid[x, y, z]` is the number of the piece in the cell (x, y, z), or -1 if it is empty.
    """

    grid: np.ndarray

    @classmethod
    def from_string(cls, text: str, size: tuple[int, int, int] | None = None) -> Puzzle:
        """Read a puzzle from a string with one character per cell.

        A dot is an empty cell, and any other character is the name of a piece. The x
        coordinate runs first, then y, then z. Spaces and line breaks are ignored. The
        default size is a cube.
        """
        text = "".join(text.split())
        if size is None:
            side = round(len(text) ** (1 / 3))
            size = (side, side, side)
        if len(text) != size[0] * size[1] * size[2]:
            raise ValueError(f"{len(text)} cells do not fill a box of size {size}")
        names = sorted(set(text) - {"."})
        cells = [names.index(c) if c != "." else -1 for c in text]
        return cls(np.array(cells, dtype=np.int64).reshape(size, order="F"))

    def __str__(self) -> str:
        """The string of `from_string`: rows separated by spaces, layers by double spaces."""
        layers = []
        for z in range(self.size[2]):
            rows = ("".join(map(_name, self.grid[:, y, z])) for y in range(self.size[1]))
            layers.append(" ".join(rows))
        return "  ".join(layers)

    @property
    def size(self) -> tuple[int, int, int]:
        return self.grid.shape

    @property
    def n_pieces(self) -> int:
        return int(self.grid.max()) + 1

    @property
    def cells(self) -> np.ndarray:
        """The grid as a vector, with x running first."""
        return self.grid.ravel(order="F")

    def piece(self, k: int) -> np.ndarray:
        """The cells of the piece k, as an array with three columns."""
        return np.argwhere(self.grid == k)

    def is_connected(self) -> bool:
        """Whether each piece is in one part."""
        return all(_is_connected(self.piece(k)) for k in range(self.n_pieces))

    def is_printable(self) -> bool:
        """Whether each piece can be printed without support, for some orientation."""
        return all(overhang(self.piece(k), best_rotation(self.piece(k))) == 0
                   for k in range(self.n_pieces))  # fmt: skip

    def cavities(self) -> np.ndarray:
        """The empty cells that cannot be seen from the outside, as a boolean array."""
        empty = np.pad(self.grid < 0, 1, constant_values=True)
        outside = np.zeros_like(empty)
        outside[0, 0, 0] = True
        queue = deque([(0, 0, 0)])
        while queue:
            cell = queue.popleft()
            for step in NEIGHBOURS:
                new = tuple(c + s for c, s in zip(cell, step, strict=True))
                inside = all(0 <= c < n for c, n in zip(new, empty.shape, strict=True))
                if inside and empty[new] and not outside[new]:
                    outside[new] = True
                    queue.append(new)
        return (empty & ~outside)[1:-1, 1:-1, 1:-1]


def rotations() -> list[np.ndarray]:
    """The 24 rotations of the cube, as matrices."""
    matrices = []
    for p in ((0, 1, 2), (1, 2, 0), (2, 0, 1), (0, 2, 1), (2, 1, 0), (1, 0, 2)):
        for signs in np.ndindex(2, 2, 2):
            matrix = np.zeros((3, 3), dtype=np.int64)
            matrix[range(3), p] = 1 - 2 * np.array(signs)
            if round(np.linalg.det(matrix)) == 1:
                matrices.append(matrix)
    return matrices


def overhang(piece: np.ndarray, rotation: np.ndarray) -> int:
    """Number of cells above the void, when the piece is printed after the rotation."""
    cells = piece @ rotation.T
    floor = cells[:, 2].min()
    solid = set(map(tuple, cells.tolist()))
    return sum(z > floor and (x, y, z - 1) not in solid for x, y, z in solid)


def best_rotation(piece: np.ndarray) -> np.ndarray:
    """The rotation with the fewest overhangs, and then with the largest base."""

    def cost(rotation):
        height = (piece @ rotation.T)[:, 2]
        return overhang(piece, rotation), -np.count_nonzero(height == height.min())

    return min(rotations(), key=cost)


def _is_connected(piece: np.ndarray) -> bool:
    remaining = set(map(tuple, piece.tolist()))
    stack = [remaining.pop()] if remaining else []
    while stack:
        x, y, z = stack.pop()
        for dx, dy, dz in NEIGHBOURS:
            new = (x + dx, y + dy, z + dz)
            if new in remaining:
                remaining.remove(new)
                stack.append(new)
    return not remaining


def _name(k: int) -> str:
    return "." if k < 0 else str(k)

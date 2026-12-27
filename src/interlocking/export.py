"""Files for BurrTools and for 3D printers."""

from __future__ import annotations

import gzip
from pathlib import Path

import numpy as np

from .puzzle import Puzzle, best_rotation


def write_burrtools(puzzle: Puzzle, path: str | Path) -> None:
    """Write an `.xmpuzzle` file, to be opened with BurrTools."""

    def voxel(text):
        x, y, z = puzzle.size
        return f'<voxel x="{x}" y="{y}" z="{z}" type="0">{text}</voxel>'

    cells, cavities = puzzle.cells, puzzle.cavities().ravel(order="F")
    n = puzzle.n_pieces
    shapes = [voxel("".join("#" if c == k else "_" for c in cells)) for k in range(n)]
    # In the result, "+" is a cell that can be empty.
    result = (
        "+" if h else "#" if c >= 0 else "_" for c, h in zip(cells, cavities, strict=True)
    )
    shapes.append(voxel("".join(result)))
    pieces = "".join(f'<shape id="{k}" count="1"/>' for k in range(n))
    document = (
        '<?xml version="1.0"?>\n<puzzle version="2"><gridType type="0"/><colors/>'
        f'<shapes>{"".join(shapes)}</shapes><problems><problem state="0">'
        f'<shapes>{pieces}</shapes><result id="{n}"/><bitmap/></problem></problems>'
        "<comment/></puzzle>\n"
    )
    with gzip.GzipFile(path, "wb", mtime=0) as file:
        file.write(document.encode())


def write_stl(puzzle: Puzzle, path: str | Path, *, cell: float = 12, gap: float = 0.25) -> None:
    """Write an STL file with all the pieces, side by side, ready to be printed.

    The lengths are in millimeters: `cell` is the side of a cell, and `gap` is the distance
    between two pieces in the assembled puzzle.
    """
    triangles, x = [], 0.0
    for k in range(puzzle.n_pieces):
        cells = puzzle.piece(k)
        cells = cells @ best_rotation(cells).T
        piece = piece_mesh(cells - cells.min(axis=0), cell, gap)
        piece = piece - piece.min(axis=(0, 1)) + [x, 0, 0]
        x = piece[..., 0].max() + cell / 2
        triangles.append(piece)
    _write_binary_stl(np.concatenate(triangles), path)


def piece_mesh(cells: np.ndarray, cell: float, gap: float) -> np.ndarray:
    """Surface of a piece, as an array of triangles (n, 3, 3).

    The points at a distance less than gap/2 of another cell are removed.
    """
    # Each cell is cut into 3 x 3 x 3 boxes: the core, and the layers of width gap/2.
    solid = np.zeros(cells.max(axis=0) + 3, dtype=bool)
    solid[tuple((cells + 1).T)] = True
    keep = np.kron(solid, np.ones((3, 3, 3), dtype=bool))
    fine = keep.copy()
    for axis in range(3):
        fine &= np.roll(fine, 1, axis) & np.roll(fine, -1, axis)
    knots = [
        (np.arange(n)[:, None] * cell + [0, gap / 2, cell - gap / 2]).ravel()
        for n in solid.shape
    ]

    triangles = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        for sign in (1, -1):
            faces = np.argwhere(fine & ~np.roll(fine, -sign, axis))
            corners = np.zeros((len(faces), 4, 3))
            for c, (du, dv) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                corners[:, c, axis] = knots[axis][faces[:, axis] + (sign > 0)]
                corners[:, c, u] = knots[u][faces[:, u] + du]
                corners[:, c, v] = knots[v][faces[:, v] + dv]
            if sign < 0:
                corners = corners[:, ::-1]
            triangles += [corners[:, [0, 1, 2]], corners[:, [0, 2, 3]]]
    return np.concatenate(triangles)


def _write_binary_stl(triangles: np.ndarray, path: str | Path) -> None:
    kind = np.dtype([("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("attribute", "<u2")])
    facets = np.zeros(len(triangles), dtype=kind)
    edges = triangles[:, 1:] - triangles[:, :1]
    normals = np.cross(edges[:, 0], edges[:, 1])
    facets["normal"] = normals / np.linalg.norm(normals, axis=1, keepdims=True)
    facets["corners"] = triangles
    with open(path, "wb") as file:
        file.write(b"interlocking puzzle".ljust(80))
        file.write(np.uint32(len(facets)).tobytes())
        file.write(facets.tobytes())

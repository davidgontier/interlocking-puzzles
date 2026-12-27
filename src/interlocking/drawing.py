"""Pictures and animations of the puzzles, with an isometric projection."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .puzzle import Puzzle
from .solver import Solution

COLORS = (
    "#e8b53a",
    "#d9483b",
    "#f3f0e8",
    "#3f7fbf",
    "#5aa469",
    "#8d6cab",
    "#e58ab0",
    "#7a7a7a",
)
SCALE = 3  # the picture is drawn larger, and then reduced

# The camera is in the direction (1, -1, 1).
RIGHT = np.array([1, 1, 0]) * np.cos(np.pi / 6)
UP = np.array([-0.5, 0.5, 1])
# Visible faces: corners of the face, lightness, direction of the neighbour.
FACES = (
    (((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), 1.0, (0, 0, 1)),
    (((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), 0.82, (0, -1, 0)),
    (((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), 0.64, (1, 0, 0)),
)


def draw(puzzle: Puzzle, positions=None, *, cell: float = 28, view=None) -> Image.Image:
    """Draw the pieces, translated by `positions` (NaN for a piece that is not shown).

    `view` is the pair of opposite corners of the picture, in units of cells. By default, it
    contains all the pieces.
    """
    if positions is None:
        positions = np.zeros((puzzle.n_pieces, 3))
    positions = np.asarray(positions, dtype=float)
    if view is None:
        view = _view(puzzle, [positions])
    low, high = view
    width, height = np.ceil((high - low) * cell * SCALE).astype(int)
    image = Image.new("RGB", (int(width), int(height)), "white")
    pen = ImageDraw.Draw(image)

    def project(points):
        points = np.asarray(points, dtype=float)
        flat = np.stack([points @ RIGHT, points @ UP], axis=-1)
        flat = (flat - low) * cell * SCALE
        return [(x, height - y) for x, y in flat.tolist()]

    for k, corner, visible in _back_to_front(puzzle, positions):
        for (corners, light, direction), shown in zip(FACES, visible, strict=True):
            if shown:
                face = corner + np.array(corners)
                pen.polygon(project(face), fill=_shade(COLORS[k % len(COLORS)], light))
                _outline(pen, puzzle, k, positions[k], face, direction, project)
    return image.resize((image.width // SCALE, image.height // SCALE), Image.LANCZOS)


def draw_pieces(puzzle: Puzzle, *, cell: float = 28) -> Image.Image:
    """The assembled puzzle, and then its pieces."""
    images = [draw(puzzle, cell=cell)]
    for k in range(puzzle.n_pieces):
        positions = np.full((puzzle.n_pieces, 3), np.nan)
        positions[k] = 0
        images.append(draw(puzzle, positions, cell=cell))
    margin = int(cell)
    width = sum(image.width + margin for image in images) - margin
    height = max(image.height for image in images)
    sheet = Image.new("RGB", (width, height), "white")
    x = 0
    for image in images:
        sheet.paste(image, (x, (height - image.height) // 2))
        x += image.width + margin
    return sheet


def animate(puzzle: Puzzle, solution: Solution, path: str | Path, *, cell: float = 20) -> None:
    """Write the solution as an animated GIF."""
    position = np.zeros((puzzle.n_pieces, 3))
    frames, durations = [position.copy()], [1200]
    for move in solution.moves:
        pieces = list(move.pieces)
        n_frames = 14 if move.leaves else 4 + 2 * abs(move.distance)
        step = np.zeros(3)
        step[move.axis] = move.distance
        for time in np.linspace(0, 1, n_frames + 1)[1:]:
            frame = position.copy()
            frame[pieces] += step * time * time * (3 - 2 * time)
            frames.append(frame)
            durations.append(40)
        position = frames[-1].copy()
        durations[-1] = 350
        if move.leaves and len(pieces) == 1:
            position[pieces] = np.nan
    durations[-1] = 1500

    stay = [np.where(np.abs(frame) > max(puzzle.size), np.nan, frame) for frame in frames]
    view = _view(puzzle, stay)
    images = [draw(puzzle, frame, cell=cell, view=view) for frame in frames]
    palette = images[0].quantize(128)
    images = [image.quantize(palette=palette, dither=Image.Dither.NONE) for image in images]
    images[0].save(path, save_all=True, append_images=images[1:], duration=durations, loop=0)


def _back_to_front(puzzle, positions):
    """The visible cells, sorted such that a cell never hides a cell that comes after."""
    corners, owners, visible = [], [], []
    for k in range(puzzle.n_pieces):
        if np.isnan(positions[k]).any():
            continue
        cells = puzzle.piece(k)
        solid = set(map(tuple, cells.tolist()))
        for x, y, z in cells.tolist():
            shown = [(x + dx, y + dy, z + dz) not in solid for _, _, (dx, dy, dz) in FACES]
            if any(shown):
                corners.append(positions[k] + (x, y, z))
                owners.append(k)
                visible.append(shown)
    corners = np.array(corners)

    # The cell i is behind j if a plane separates them, with j on the side of the camera.
    n, eps = len(corners), 1e-6
    a, b = corners[:, None], corners[None]
    behind = (
        (a[..., 0] + 1 <= b[..., 0] + eps)
        | (a[..., 1] >= b[..., 1] + 1 - eps)
        | (a[..., 2] + 1 <= b[..., 2] + eps)
    )
    flat = np.stack([corners @ RIGHT, corners @ UP], axis=-1)
    close = (np.abs(flat[:, None] - flat[None]) < 2).all(axis=-1)
    behind &= close & ~behind.T
    remaining = behind.sum(axis=0)
    depth = corners @ (1, -1, 1)
    todo = set(range(n))
    while todo:
        i = min(todo, key=lambda j: (remaining[j], depth[j]))
        todo.remove(i)
        remaining = remaining - behind[i]
        yield owners[i], corners[i], visible[i]


def _outline(pen, puzzle, k, position, face, direction, project):
    """Draw the edges between two faces that are not in the same plane, or not of k."""
    cells = np.rint(face - position).astype(int)
    for a, b in zip(range(4), (1, 2, 3, 0), strict=True):
        edge = cells[b] - cells[a]
        outward = np.cross(edge, direction)
        middle = cells.mean(axis=0)
        inside = np.floor(middle - 0.5 * np.array(direction)).astype(int)
        side = np.sign((cells[a] + cells[b]) / 2 - middle).astype(int)
        side = np.where(np.abs(outward) > 0, side, 0)
        neighbour = inside + side
        flat = _is_piece(puzzle, k, neighbour) and not _is_piece(
            puzzle, k, neighbour + np.array(direction)
        )
        if not flat:
            pen.line(project(face[[a, b]]), fill="#2b2b2b", width=2 * SCALE - 1)


def _is_piece(puzzle, k, cell):
    inside = all(0 <= c < n for c, n in zip(cell, puzzle.size, strict=True))
    return inside and puzzle.grid[tuple(cell)] == k


def _view(puzzle, frames):
    points = []
    for positions in frames:
        for k in range(puzzle.n_pieces):
            if not np.isnan(positions[k]).any():
                cells = positions[k] + puzzle.piece(k)
                points += [cells, cells + 1, cells + (0, 1, 0), cells + (1, 0, 0)]
                points += [cells + (0, 0, 1), cells + (1, 1, 0)]
    points = np.concatenate(points)
    flat = np.stack([points @ RIGHT, points @ UP], axis=-1)
    return flat.min(axis=0) - 0.3, flat.max(axis=0) + 1.0


def _shade(color, light):
    return tuple(int(light * int(color[i : i + 2], 16)) for i in (1, 3, 5))

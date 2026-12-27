"""Number of ways to put the pieces together."""

from __future__ import annotations

from .puzzle import Puzzle, rotations


def count_assemblies(puzzle: Puzzle) -> int:
    """Number of ways to build the shape of the puzzle, up to its rotations.

    The pieces can be rotated. All the visible cells must be filled, and the hidden cells can
    be empty. We do not check whether the pieces can move to these positions.
    """
    return len(assemblies(puzzle))


def assemblies(puzzle: Puzzle) -> set[tuple[int, ...]]:
    """All the assemblies: for each of them, one bit mask per piece."""
    size = puzzle.size
    allowed = (puzzle.grid >= 0) | puzzle.cavities()
    box = {tuple(cell): 1 << n for n, cell in enumerate(_cells(allowed))}
    required = sum(box[tuple(cell)] for cell in _cells(puzzle.grid >= 0))

    placements = [_placements(puzzle.piece(k), box, size) for k in range(puzzle.n_pieces)]
    order = sorted(range(puzzle.n_pieces), key=lambda k: len(placements[k]))
    hidden = len(box) - required.bit_count()
    found = []

    def extend(depth, filled, chosen):
        if depth == len(order):
            if filled & required == required:
                found.append(tuple(chosen[k] for k in range(len(order))))
            return
        for mask in placements[order[depth]]:
            if not mask & filled:
                extend(depth + 1, filled | mask, {**chosen, order[depth]: mask})

    if hidden >= 0:
        extend(0, 0, {})
    return _up_to_rotations(found, box, size)


def _cells(array):
    return zip(*(axis.tolist() for axis in array.nonzero()), strict=True)


def _placements(piece, box, size) -> list[int]:
    """The bit masks of all the rotated and translated copies of the piece in the box."""
    masks = set()
    for rotation in rotations():
        cells = piece @ rotation.T
        cells = cells - cells.min(axis=0)
        extent = cells.max(axis=0)
        for dx in range(size[0] - extent[0]):
            for dy in range(size[1] - extent[1]):
                for dz in range(size[2] - extent[2]):
                    bits = [box.get((x + dx, y + dy, z + dz)) for x, y, z in cells.tolist()]
                    if None not in bits:
                        masks.add(sum(bits))
    return sorted(masks)


def _up_to_rotations(found, box, size):
    """Keep one assembly for each orbit of the rotations that preserve the shape."""
    cells = list(box)
    symmetries = []
    for rotation in rotations():
        # Rotation around the center of the box, in doubled coordinates.
        images = []
        for cell in cells:
            centered = [2 * c - (n - 1) for c, n in zip(cell, size, strict=True)]
            image = rotation @ centered
            back = [(int(c) + n - 1) / 2 for c, n in zip(image, size, strict=True)]
            images.append(box.get(tuple(back)))
        if None not in images:
            symmetries.append(images)

    def turn(mask, images):
        return sum(image for n, image in enumerate(images) if mask >> n & 1)

    return {
        min(tuple(turn(mask, images) for mask in assembly) for images in symmetries)
        for assembly in found
    }

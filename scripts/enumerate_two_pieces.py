"""Exhaustive search: all the 3 x 3 x 3 puzzles with two pieces.

There are 26 visible cells, and the central cell is in one of the pieces, or empty. We can
exchange the two pieces, so we have to test 3 * 2^25 puzzles. This takes a few minutes.
"""

import numpy as np
from numba import njit

from interlocking import Puzzle
from interlocking.solver import fast_levels, overlap_tables

SIZE = np.array([3, 3, 3])


def layer(axis, position):
    """Bit mask of the cells of a layer."""
    cells = np.indices((3, 3, 3))[axis].ravel(order="F")
    return sum(1 << n for n in np.flatnonzero(cells == position).tolist())


SHIFTS = np.array([1, 3, 9])
NOT_LAST = np.array([(1 << 27) - 1 - layer(axis, 2) for axis in range(3)])
NOT_FIRST = np.array([(1 << 27) - 1 - layer(axis, 0) for axis in range(3)])


@njit
def is_connected(piece):
    if piece == 0:
        return False
    part = piece & -piece
    while True:
        new = part
        for axis in range(3):
            new |= (part & NOT_LAST[axis]) << SHIFTS[axis]
            new |= (part & NOT_FIRST[axis]) >> SHIFTS[axis]
        new &= piece
        if new == part:
            return part == piece
        part = new


@njit
def enumerate_puzzles():
    """Number of puzzles for each level (0: locked pieces), and an example for each level."""
    counts = np.zeros(100, np.int64)
    examples = np.zeros((100, 27), np.int64)
    cells = np.zeros(27, np.int64)
    start = np.zeros((2, 3), np.int64)
    center = 1 << 13
    full = (1 << 27) - 1
    for half in range(1 << 25):
        # The last cell is in the piece 0. We insert the central cell.
        ones = (half & (center - 1)) | ((half >> 13) << 14)
        for middle in (-1, 0, 1):
            one = ones | center if middle == 1 else ones
            zero = full & ~ones & ~center
            if middle == 0:
                zero |= center
            if not is_connected(one) or not is_connected(zero):
                continue
            for n in range(27):
                cells[n] = one >> n & 1
            if middle == -1:
                cells[13] = -1
            overlap = overlap_tables(cells, SIZE, 2)
            level = fast_levels(overlap, SIZE, np.arange(2), start, 1000)[0]
            if counts[level] == 0:
                examples[level] = cells
            counts[level] += 1
    return counts, examples


def main():
    counts, examples = enumerate_puzzles()
    print(f"{counts.sum()} puzzles with two connected pieces")
    for level in np.flatnonzero(counts):
        example = Puzzle(examples[level].reshape(3, 3, 3, order="F"))
        print(f"level {level}: {counts[level]} puzzles, for instance {example}")


if __name__ == "__main__":
    main()

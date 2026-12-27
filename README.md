# Interlocking puzzles

[![tests](https://github.com/davidgontier/interlocking-puzzles/actions/workflows/tests.yml/badge.svg)](https://github.com/davidgontier/interlocking-puzzles/actions/workflows/tests.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Designs: CC BY-NC 4.0](https://img.shields.io/badge/designs-CC%20BY--NC%204.0-lightgrey.svg)](LICENSE-DESIGNS.md)

A cube, made of three or four pieces... and you need ten moves to
remove the first piece. 

This repository contains some of these puzzles, ready for a 3D printer, and the program that found them.

![Four puzzles](figures/photos.jpg)

*The puzzles 1 to 4.*

David Gontier designed the first puzzles, and wrote the initial code, between 2019 and 2021. The code was entirely rewritten by Claude Opus 5.6 in 2026, and it found several new interesting puzzles. 

## The puzzles

The **level** is the number of moves needed to remove the first piece, then the second one, and so on. A move is a slide of one or several pieces, by any distance. A puzzle is **printable** if it can be 3d-printed without support.

| | Puzzle | Size | Pieces | Level | Printable | Found by |
|---|---|---|---|---|---|---|
| <img src="puzzles/01-printable/cube.png" width="90"> | [1. Printable](puzzles/01-printable/) | 4 x 4 x 4 | 4 | **5-1-1** | yes | David, 2019 |
| <img src="puzzles/02-three-pieces/cube.png" width="90"> | [2. Three pieces](puzzles/02-three-pieces/) | 4 x 4 x 4 | 3 | **10-4** | no | David, 2019 |
| <img src="puzzles/03-large-cube/cube.png" width="90"> | [3. Large cube](puzzles/03-large-cube/) | 5 x 5 x 5 | 3 | **13-9** | no | David, 2020 |
| <img src="puzzles/04-four-pieces/cube.png" width="90"> | [4. Four pieces](puzzles/04-four-pieces/) | 4 x 4 x 4 | 4 | **9-4-6** | no | David, 2020 |
| <img src="puzzles/05-three-pieces/cube.png" width="90"> | [5. Three pieces](puzzles/05-three-pieces/) | 4 x 4 x 4 | 3 | **15-2** | no | Claude, 2026 |
| <img src="puzzles/06-four-pieces/cube.png" width="90"> | [6. Four pieces](puzzles/06-four-pieces/) | 4 x 4 x 4 | 4 | **12-2-2** | no | Claude, 2026 |
| <img src="puzzles/07-printable/cube.png" width="90"> | [7. Printable](puzzles/07-printable/) | 4 x 4 x 4 | 4 | **7-1-4** | yes | Claude, 2026 |
| <img src="puzzles/08-large-cube/cube.png" width="90"> | [8. Large cube](puzzles/08-large-cube/) | 5 x 5 x 5 | 3 | **22-5** | no | Claude, 2026 |
| <img src="puzzles/09-large-printable/cube.png" width="90"> | [9. Large printable](puzzles/09-large-printable/) | 5 x 5 x 5 | 4 | **13-3-5** | yes | Claude, 2026 |

Click on a name to see the pieces, the files, and the solution (it is hidden, no spoiler).
Each puzzle has only one solution, even if the pieces are rotated.

**Where to start?** The puzzle 1 is easy to print, and already a good challenge. The puzzle 2
is David's favorite.

## Print a puzzle

- Each folder contains an STL file with all the pieces, for cells of 12 mm and a gap of
  0.25 mm. You can change these values:

  ```python
  from interlocking import Puzzle
  from interlocking.export import write_stl

  puzzle = Puzzle.from_string(
      "1100 0000 0220 0222  1002 2000 0.11 2222  1002 2220 0.10 1112  1122 1222 1200 1222"
  )
  write_stl(puzzle, "puzzle.stl", cell=15, gap=0.3)
  ```

- The **printable** puzzles do not need any support. For the other ones, use supports, or cut
  the pieces and glue them. The files `*-joints.scad` contain pieces with joints, for the
  puzzles 2, 3 and 4.
- The files `*-beveled.stl` have nicer edges (puzzles 1 and 2). They were made with
  [puzzlecad](https://github.com/aaron-siegel/puzzlecad), by Aaron Siegel. You also need this
  library to open the `.scad` files.
- The files `*.xmpuzzle` can be opened with [BurrTools](https://github.com/burr-tools/burr-tools),
  which shows the solution in 3D.

Let me know if you print one puzzle (with pictures)!

## Find your own puzzle

You need Python 3.10 or later.

```bash
git clone https://github.com/davidgontier/interlocking-puzzles.git
cd interlocking-puzzles
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

A puzzle is a string with one character per cell: the name of the piece, or a dot for an
empty cell.

```python
from interlocking import Puzzle, count_assemblies, search, solve

puzzle = Puzzle.from_string(
    "1100 0000 0220 0222  1002 2000 0.11 2222  1002 2220 0.10 1112  1122 1222 1200 1222"
)
solution = solve(puzzle)
solution.levels  # (10, 4)
print(*solution.moves, sep="\n")  # spoiler!
count_assemblies(puzzle)  # 1

for seed, levels, puzzle in search((4, 4, 4), n_pieces=3, seeds=range(10)):
    print(levels, puzzle)
```

The scripts save the best puzzles in `data/found.csv`:

```bash
python scripts/find_puzzles.py --size 5 5 5 --pieces 3 --seeds 1000 1030
python scripts/find_puzzles.py --pieces 4 --printable --steps 30000 --temperatures 0.02 0.02
```

| File | Content |
|---|---|
| `src/interlocking/puzzle.py` | puzzles and pieces |
| `src/interlocking/solver.py` | shortest solution |
| `src/interlocking/assembly.py` | number of ways to build the puzzle |
| `src/interlocking/annealing.py` | search of difficult puzzles |
| `src/interlocking/drawing.py`, `export.py` | pictures, STL and BurrTools files |
| `scripts/` | searches, and files of the folder `puzzles/` |
| `data/first_collection.csv` | 98 puzzles found by David between 2019 and 2021 |
| `data/found.csv` | puzzles found in 2026 |

## How does it work?

**Solving a puzzle is easy.** A state of the puzzle is given by the positions $x_i$ of the pieces $P_i$. We explore all the states, starting from the assembled cube, with a breadth-first search. The pieces $i$ and $j$ overlap if and only if $x_i - x_j$ belongs to the set $P_j - P_i$ of the differences between their cells. We compute these sets once. Then, each move is tested with a few look-ups in a table, and solving a puzzle takes less than 0.1 millisecond. The graphs are surprisingly small: only 33 states for the puzzle 5. A difficult puzzle is not a large maze, but a long corridor.

**Finding a difficult puzzle is hard.** There are about $10^{31}$ ways to fill a
$4 \times 4 \times 4$ cube with three pieces. We start from a trivial puzzle, and change the
piece of one cell at a time. We keep the changes which increase the level. We also accept
some changes which decrease it, less and less often: this is simulated annealing.

**Printable puzzles.** A piece can be printed without support if each cell is above another
one, except at the base.

## Some results

These results are the best ones that we found. Nothing proves that they are optimal, except
in the first case. 

| Size | Pieces | David, 2019-2021 | This code, 2026 |
|---|---|---|---|
| 3 x 3 x 3 | 3 |  | 2-3 |
| 4 x 4 x 4 | 3 | 10-4 | 15-2 |
| 4 x 4 x 4 | 4 | 10-1-1 | 12-2-2 |
| 4 x 4 x 4 | 4, printable | 5-2-1 | 7-1-4 |
| 5 x 5 x 5 | 3 | 15-5 | 24-4 |
| 5 x 5 x 5 | 4, printable |  | 13-3-5 |



**Rotations.** The program only slides the pieces. Can we find a shortcut by rotating them?
We tested the puzzles of the list with BurrTools, which can try some rotations by 90 degrees.
The first level does not change, except for the puzzle 5: the first piece can then be removed
in 11 moves instead of 15. 

## Related work

- The story began with a challenge between Richard Gain and Bram Cohen: find a printable
  4 x 4 x 4 cube with a first level higher than 1 ([3D Printing Industry, 2013](https://3dprintingindustry.com/news/3d-printable-interlocking-puzzle-by-bram-cohen-4346/)). Bram Cohen found a level 4. The puzzle 1 has level 5, and the puzzle 7 has level 7.
- R. Chen, Z. Wang, P. Song and B. Bickel, *Computational design of high-level interlocking
  puzzles*, ACM Trans. Graph. **41**, no. 4 (2022), [doi:10.1145/3528223.3530071](https://doi.org/10.1145/3528223.3530071). They build the puzzles with another method, and compare it with David's first algorithm.
- [BurrTools](https://github.com/burr-tools/burr-tools), by Andreas Röver, is the reference program to solve these puzzles. We used it to check all the levels of the list.

## License

The code is distributed under the [MIT license](LICENSE). The puzzles, the pictures and the files to print are under the [CC BY-NC 4.0 license](LICENSE-DESIGNS.md): you can print, share and modify them, but not sell them.

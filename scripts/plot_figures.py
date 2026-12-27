"""Write the pictures and the files of the puzzles of data/puzzles.json.

For each puzzle, the folder puzzles/ contains pictures, an STL file, a BurrTools file, and the
solution (text and GIF).
"""

import json
from pathlib import Path

from interlocking import Puzzle, count_assemblies, solve
from interlocking.drawing import animate, draw, draw_pieces
from interlocking.export import write_burrtools, write_stl

ROOT = Path(__file__).parents[1]


def photos(folder):
    """Links to the photos, if there are some."""
    return [
        line
        for path in sorted(folder.glob("photo-*.jpg"))
        for line in (f'<img src="{path.name}" width="350">', "")
    ]


def export(entry):
    puzzle = Puzzle.from_string(entry["puzzle"], tuple(entry["size"]))
    solution = solve(puzzle)
    levels = "-".join(map(str, solution.levels))
    folder = ROOT / "puzzles" / entry["name"]
    folder.mkdir(parents=True, exist_ok=True)

    draw(puzzle).save(folder / "cube.png")
    draw_pieces(puzzle).save(folder / "pieces.png")
    write_stl(puzzle, folder / f"{entry['name']}.stl")
    write_burrtools(puzzle, folder / f"{entry['name']}.xmpuzzle")
    animate(puzzle, solution, folder / "solution.gif")

    lines = [
        f"# Solution of {entry['name']}",
        "",
        f"This puzzle has {puzzle.n_pieces} pieces, and its levels are {levels}.",
        "To build the puzzle, read the moves from the last one to the first one.",
        "",
        "The pieces are numbered from 0, from left to right in the second picture. In the",
        "pictures, *right* goes to the lower right, *left* to the upper left, *back* to the",
        "upper right, and *front* to the lower left.",
        "",
        "![Assembled puzzle](cube.png)",
        "",
        "![Pieces](pieces.png)",
        "",
        *photos(folder),
        "<details>",
        "<summary><b>Show the solution</b></summary>",
        "",
        "![Solution](solution.gif)",
        "",
        *(f"{n}. {move}" for n, move in enumerate(solution.moves, start=1)),
        "",
        "The puzzle, with one digit per cell (layers from bottom to top):",
        "",
        "```text",
        str(puzzle).replace("  ", "\n"),
        "```",
        "",
        "</details>",
        "",
    ]
    (folder / "README.md").write_text("\n".join(lines))
    print(f"{entry['name']}: {levels}, {count_assemblies(puzzle)} assembly")


def main():
    for entry in json.loads((ROOT / "data" / "puzzles.json").read_text()):
        export(entry)


if __name__ == "__main__":
    main()

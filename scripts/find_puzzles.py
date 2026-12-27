"""Look for difficult puzzles, and add them to data/found.csv.

Example: python scripts/find_puzzles.py --size 4 4 4 --pieces 3 --seeds 0 40
"""

import argparse
import csv
import os
from pathlib import Path

from interlocking import count_assemblies, search

FILE = Path(__file__).parents[1] / "data" / "found.csv"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--size", type=int, nargs=3, default=(4, 4, 4))
    parser.add_argument("--pieces", type=int, default=3)
    parser.add_argument("--seeds", type=int, nargs=2, default=(0, 40), help="first and last+1")
    parser.add_argument("--steps", type=int, default=1_000_000)
    parser.add_argument("--temperatures", type=float, nargs=2, default=(1.0, 0.1))
    parser.add_argument("--printable", action="store_true", help="no support when printed")
    parser.add_argument(
        "--best", type=int, default=0, help="write only this first level or more"
    )
    parser.add_argument("--workers", type=int, default=os.cpu_count())
    args = parser.parse_args()

    new_file = not FILE.exists()
    with FILE.open("a", newline="") as file:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(
                ["size", "pieces", "steps", "seed", "levels", "assemblies", "puzzle"]
            )
        results = search(
            tuple(args.size),
            args.pieces,
            seeds=range(*args.seeds),
            n_steps=args.steps,
            temperatures=tuple(args.temperatures),
            printable=args.printable,
            workers=args.workers,
        )
        for seed, levels, puzzle in results:
            if levels[0] < args.best:
                continue
            size, level = "x".join(map(str, args.size)), "-".join(map(str, levels))
            assemblies = count_assemblies(puzzle)
            writer.writerow([size, args.pieces, args.steps, seed, level, assemblies, puzzle])
            file.flush()
            print(f"seed {seed}: {level} ({assemblies} assembly)  {puzzle}", flush=True)


if __name__ == "__main__":
    main()

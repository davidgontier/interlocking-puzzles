"""Interlocking puzzles: solve them, and look for difficult ones."""

from .annealing import search
from .assembly import count_assemblies
from .puzzle import Puzzle
from .solver import Move, Solution, solve

__version__ = "1.0.0"

__all__ = ["Move", "Puzzle", "Solution", "count_assemblies", "search", "solve"]

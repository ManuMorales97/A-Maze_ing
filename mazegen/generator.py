import random

from mazegen.maze import Grid, new_grid
from mazegen.algorithms import carve_perfect, braid
from mazegen.solver import solve
from .pattern42 import pattern_cells


class MazeGenerator:
    """Generate a maze and give access to its structure and solution"""

    def __init__(self, width: int, height: int,
                 entry: tuple[int, int] = (0, 0),
                 exit_: tuple[int, int] | None = None,
                 seed: int | None = None,
                 perfect: bool = False) -> None:
        """Validate and store the parameters.

        Raises: 
            ValueError if they are not valid.
        """
        if width < 1 or height < 1:
            raise ValueError("width and height must be positive")
        if exit_ is None:
            exit_ = (width - 1, height - 1)
        if not (0 <= entry[0] < width and 0 <= entry[1] < height):
            raise ValueError(f"entry {entry} is outside the maze")
        if not (0 <= exit_[0] < width and 0 <= exit_[1] < height):
            raise ValueError(f"exit {exit_} is outside the maze")
        if entry == exit_:
            raise ValueError("entry and exit must be different")
        blocked = pattern_cells(width, height)
        if entry in blocked:
            raise ValueError(f"entry {entry} is on the 42 pattern")
        if exit_ in blocked:
            raise ValueError(f"exit {exit_} is on the 42 pattern")
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit_
        self.perfect = perfect
        self.seed = seed if seed is not None else random.randrange(2 ** 32)
        self._rng = random.Random(self.seed)
        self.grid: Grid = []
        self.blocked: set[tuple[int, int]] = blocked
        self.solution = ""
        self.has_42 = bool(self.blocked)
        self._generated = False

    def generate(self, seed: int | None = None) -> None:
        """Generate a maze (reproducible if a seed is given)."""
        if seed is not None:
            self.seed = seed
        elif self._generated:
            self.seed = random.randrange(2 ** 32)
        self._generated = True
        self._rng = random.Random(self.seed)
        self.grid = new_grid(self.width, self.height)
        self.solution = ""
        carve_perfect(self.grid, self._rng, self.blocked, self.entry)
        if not self.perfect:
            braid(self.grid, self._rng, self.blocked)
        self.solution = solve(self.grid, self.entry, self.exit)

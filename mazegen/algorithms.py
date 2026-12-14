import random

from mazegen.maze import Grid, neighbors, remove_wall


def carve_perfect(grid: Grid, rng: random.Random,
                  blocked: set[tuple[int, int]],
                  start: tuple[int, int]) -> None:
    """ Carve a perfect maze with a randomised DFS (explicit stack)
        Cells in 'blocked' are necer visited. Only 'rng' is used for
        randomness, so the same seed always gives the same maze.
        """
    visited = {start}
    stack = [start]
    while stack:
        x, y = stack[-1]
        print(len(stack), x, y)
        options: list[tuple[int, int, int]] = []
        for d, nx, ny in neighbors(grid, x, y):
            if (nx, ny) not in visited and (nx, ny) not in blocked:
                options.append((d, nx, ny))
        if options:
            d, nx, ny = rng.choice(options)
            remove_wall(grid, x, y, d)
            visited.add((nx, ny))
            stack.append((nx, ny))
        else:
            stack.pop()

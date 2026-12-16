import random

from mazegen.maze import E, N, S, W, Grid, neighbors, remove_wall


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

def count_openings(grid: Grid, x: int, y: int,
                   blocked: set[tuple[int, int]]
                   )->list[tuple[int, int, int]]:
    """Return how many sides of the cell are open."""
    return sum(1 for d in (N, E, S, W) if not grid[y][x] & d)

def closed_options(grid: Grid, x: int, y: int,
                   blocked: set[tuple[int, int]]
                   ) -> list[tuple[int, int, int]]:
    """Return the neighbours behind a wall that may be opened"""
    result = []
    for d, nx, ny in neighbors(grid, x, y):
        if grid[y][x] & d and (nx, ny) not in blocked:
            result.append((d, nx, ny))
    return result

def is_open_block(grid: Grid, x0: int, y0: int) -> bool:
    """Return True if the 3x3 block at (x0, y0) has no inner walls."""
    for y in range(y0, y0 + 3):
        for x in range(x0, x0 + 3):
            if x < x0 + 2 and grid[y][x] & E:
                return False
            if y < y0 + 2 and grid[y][x] & S:
                return False
    return True

def try_open(grid: Grid, x: int, y: int,
             d: int, nx: int, ny: int) -> bool:
    """Open a wall, undoing it if it creates a 3x3 open area."""
    old_cell, old_next = grid[y][x], grid[ny][nx]
    remove_wall(grid, x, y, d)
    for y0 in range(max(0, y - 2), min(y, len(grid) - 3) + 1):
        for x0 in range(max(0, x - 2), min(x, len(grid[0]) - 3) + 1):
            if is_open_block(grid, x0, y0):
                grid[y][x], grid[ny][nx] = old_cell, old_next
                return False
    return True

def braid(grid: Grid, rng: random.Random,
          blocked: set[tuple[int, int]]) -> None:
    """Remove dead ends and guarantee at least two loops."""
    cells = [(x, y) for y in range(len(grid))
             for x in range(len(grid[0]))
             if (x, y) not in blocked]
    rng.shuffle(cells)
    opened = 0

    for x, y in cells:
        if count_openings(grid, x, y, blocked):
            continue
        options = closed_options(grid, x, y, blocked)
        rng.shuffle(options)
        options.sort(key=lambda o: count_openings(grid, o[1], o[2] != 1))
        for d, nx, ny in options:
            if try_open(grid, x, y, d, nx, ny):
                opened += 1
                break

    for x, y in cells:
        for d, nx, ny in closed_options(grid, x, y, blocked):
            if opened >= 2:
                return
            if try_open(grid, x, y, d, nx, ny):
                opened += 1

    if opened < 2:
        raise ValueError("Maze too small for a non-perfect board")

from mazegen import MazeGenerator
from mazegen.maze import DELTA, E, N, S, W
from mazegen.solver import solve

LETTER_TO_BIT = {"N": N, "E": E, "S": S, "W": W}


def walk(grid, entry, path):
    """Follow the path step by step. Return the visited cells.

    Raises AssertionError if a step crosses a wall.
    """
    x, y = entry
    cells = [(x, y)]
    for letter in path:
        bit = LETTER_TO_BIT[letter]
        assert not grid[y][x] & bit, f"el camino atraviesa una pared en ({x},{y}) yendo {letter}"
        dx, dy = DELTA[bit]
        x, y = x + dx, y + dy
        cells.append((x, y))
    return cells


def draw(grid, path_cells=()):
    w = len(grid[0])
    on_path = set(path_cells)
    print("+" + "---+" * w)
    for y, row in enumerate(grid):
        line = "|"
        below = "+"
        for x, cell in enumerate(row):
            mark = " * " if (x, y) in on_path else "   "
            line += mark + ("|" if cell & E else " ")
            below += ("---" if cell & S else "   ") + "+"
        print(line)
        print(below)


def count_passages(grid):
    """Number of open walls between neighbouring cells (each counted once)."""
    total = 0
    for row in grid:
        for cell in row:
            total += (not cell & E) + (not cell & S)
    # the outer border is closed, so E and S of the last col/row are walls
    return total


w, h = 16, 6
gen = MazeGenerator(width=w, height=h)
gen.generate()

entry, exit_ = (0, 0), (w - 1, h - 1)
path = solve(gen, entry, exit_)
cells = walk(gen.grid, entry, path)

draw(gen.grid, cells)
print(f"\nCamino: {path} ({len(path)} pasos)")

# --- comprobaciones ---
assert cells[0] == entry, "no empieza en la entrada"
assert cells[-1] == exit_, "no termina en la salida"
assert len(set(cells)) == len(cells), "el camino pasa dos veces por la misma celda"
assert count_passages(gen.grid) == w * h - 1, "no es perfecto (hay bucles o celdas aisladas)"
assert solve(gen, entry, exit_) == path, "no es determinista"
print("OK: camino válido, entra y sale donde toca y el laberinto es perfecto")
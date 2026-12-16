"""Draw a maze in the terminal using ANSI colours."""

from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple

# Wall bits, as defined in the subject.
N, E, S, W = 1, 2, 4, 8

# Kinds of tile on the canvas.
OPEN, WALL, PATH, ENTRY, EXIT, PATTERN = range(6)

# 256-colour ANSI palette indices for the walls, path, entry, exit, and '42'.
WALL_COLORS = [196, 208, 226, 46, 21, 93]
PATH_COLOR = 183
ENTRY_COLOR = 129
EXIT_COLOR = 183
DEFAULT_42_COLOR = WALL_COLORS[0]

STEP: Dict[str, Tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}

MENU = (
    "\n1. Re-generate a new maze\n"
    "2. Show/Hide the shortest path\n"
    "3. Change wall colour\n"
    "4. Change '42' colour\n"
    "5. Quit\n"
    "Choice (1-5): "
)


@dataclass
class MazeData:
    """Everything needed to draw and save one maze."""

    grid: List[List[int]]
    entry: Tuple[int, int]
    exit_cell: Tuple[int, int]
    path: str


def _check_path(
    entry: Tuple[int, int],
    path: str,
    width: int,
    height: int,
) -> None:
    """Raise ValueError if the path has bad letters or leaves the maze."""
    x, y = entry
    for index, letter in enumerate(path):
        if letter not in STEP:
            raise ValueError(
                f"invalid path letter '{letter}' at position {index}, "
                "expected N, E, S or W"
            )
        dx, dy = STEP[letter]
        x, y = x + dx, y + dy
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError(
                f"path leaves the maze at position {index} ({x},{y})"
            )


def build_canvas(
    grid: List[List[int]],
    entry: Tuple[int, int],
    exit_cell: Tuple[int, int],
    path: str,
    show_path: bool,
) -> List[List[int]]:
    """Turn the grid into a canvas of tile kinds.

    Args:
        grid: Rows of cell values (0-15).
        entry: Entry coordinates (x, y).
        exit_cell: Exit coordinates (x, y).
        path: Shortest path as letters N, E, S, W.
        show_path: Whether to mark the path.

    Returns:
        A (2*height+1) x (2*width+1) matrix of tile kinds.
    """
    height = len(grid)
    width = len(grid[0])
    _check_path(entry, path, width, height)
    canvas = [[WALL] * (2 * width + 1) for _ in range(2 * height + 1)]

    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            cy, cx = 2 * y + 1, 2 * x + 1
            canvas[cy][cx] = OPEN
            if not cell & N:
                canvas[cy - 1][cx] = OPEN
            if not cell & E:
                canvas[cy][cx + 1] = OPEN
            if not cell & S:
                canvas[cy + 1][cx] = OPEN
            if not cell & W:
                canvas[cy][cx - 1] = OPEN

    _mark_pattern(grid, canvas)

    if show_path:
        x, y = entry
        for letter in path:
            dx, dy = STEP[letter]
            canvas[2 * y + 1 + dy][2 * x + 1 + dx] = PATH
            x, y = x + dx, y + dy
            canvas[2 * y + 1][2 * x + 1] = PATH

    canvas[2 * entry[1] + 1][2 * entry[0] + 1] = ENTRY
    canvas[2 * exit_cell[1] + 1][2 * exit_cell[0] + 1] = EXIT
    return canvas


def _mark_pattern(grid: List[List[int]], canvas: List[List[int]]) -> None:
    """Mark fully closed cells (value 15), which form the '42'."""
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell != 15:
                continue
            canvas[2 * y + 1][2 * x + 1] = PATTERN
            if x + 1 < len(row) and row[x + 1] == 15:
                canvas[2 * y + 1][2 * x + 2] = PATTERN
            if y + 1 < len(grid) and grid[y + 1][x] == 15:
                canvas[2 * y + 2][2 * x + 1] = PATTERN


def render_maze(
    grid: List[List[int]],
    entry: Tuple[int, int],
    exit_cell: Tuple[int, int],
    path: str,
    show_path: bool = True,
    wall_color: int = WALL_COLORS[0],
    color_42: int = DEFAULT_42_COLOR,
) -> str:
    """Render the maze as a string with ANSI colours.

    Args:
        grid: Rows of cell values (0-15).
        entry: Entry coordinates (x, y).
        exit_cell: Exit coordinates (x, y).
        path: Shortest path as letters N, E, S, W.
        show_path: Whether to draw the path.
        wall_color: 256-colour ANSI palette index for the walls.
        color_42: 256-colour ANSI palette index for the '42' pattern.

    Returns:
        The drawing, one canvas row per line.
    """
    colors: Dict[int, int] = {
        WALL: wall_color,
        PATH: PATH_COLOR,
        ENTRY: ENTRY_COLOR,
        EXIT: EXIT_COLOR,
        PATTERN: color_42,
    }
    canvas = build_canvas(grid, entry, exit_cell, path, show_path)
    lines = []
    for row in canvas:
        tiles = []
        for kind in row:
            if kind == OPEN:
                tiles.append("  ")
            else:
                tiles.append(f"\033[48;5;{colors[kind]}m  \033[0m")
        lines.append("".join(tiles))
    return "\n".join(lines)


def _next_42_color(current: int) -> int:
    """Return the next colour in the cycle for the '42' pattern."""
    options = WALL_COLORS
    index = options.index(current) if current in options else -1
    return options[(index + 1) % len(options)]


def run_menu(
    regenerate: Callable[[], MazeData],
    on_new_maze: Callable[[MazeData], None],
) -> None:
    """Show the maze and loop on a menu until the user quits.

    Args:
        regenerate: Returns a brand new maze each time it is called.
        on_new_maze: Called with every maze shown (e.g. to save it).
    """
    maze = regenerate()
    on_new_maze(maze)
    show_path = True
    wall_index = 0
    color_42 = DEFAULT_42_COLOR

    while True:
        print(render_maze(
            maze.grid, maze.entry, maze.exit_cell, maze.path,
            show_path, WALL_COLORS[wall_index], color_42,
        ))
        try:
            choice = input(MENU).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            return

        if choice == "1":
            maze = regenerate()
            on_new_maze(maze)
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            wall_index = (wall_index + 1) % len(WALL_COLORS)
        elif choice == "4":
            color_42 = _next_42_color(color_42)
        elif choice == "5":
            print("Bye!")
            return
        else:
            print(f"Invalid option '{choice}', choose 1-5.")

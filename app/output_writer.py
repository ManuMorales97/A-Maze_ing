"""Write a maze to the hexadecimal output file format."""

from typing import List, Tuple


class OutputError(Exception):
    """Raised when a maze cannot be formatted or written."""


def _check_inputs(
    grid: List[List[int]],
    entry: Tuple[int, int],
    exit_cell: Tuple[int, int],
    path: str,
) -> None:
    """Raise OutputError if the data breaks the output contract."""
    if not grid or not grid[0]:
        raise OutputError("grid is empty")
    width = len(grid[0])
    for y, row in enumerate(grid):
        if len(row) != width:
            raise OutputError(
                f"row {y} has {len(row)} cells, expected {width}"
            )
        for x, cell in enumerate(row):
            if not 0 <= cell <= 15:
                raise OutputError(
                    f"cell ({x},{y}) is {cell}, expected 0-15"
                )
    for name, (x, y) in (("entry", entry), ("exit", exit_cell)):
        if not (0 <= x < width and 0 <= y < len(grid)):
            raise OutputError(f"{name} {x},{y} is outside the maze")
    bad = sorted(set(path) - set("NESW"))
    if bad:
        raise OutputError(f"invalid path letters: {', '.join(bad)}")


def format_maze(
    grid: List[List[int]],
    entry: Tuple[int, int],
    exit_cell: Tuple[int, int],
    path: str,
) -> str:
    """Build the full output text for a maze.

    Cells are written as one UPPERCASE hexadecimal digit each.

    Args:
        grid: Rows of cell values (0-15), one int per cell.
        entry: Entry coordinates (x, y).
        exit_cell: Exit coordinates (x, y).
        path: Shortest path as letters N, E, S, W.

    Returns:
        The complete file content, every line ending in a newline.

    Raises:
        OutputError: If the data breaks the output contract.
    """
    _check_inputs(grid, entry, exit_cell, path)
    lines = ["".join(f"{cell:X}" for cell in row) for row in grid]
    lines.append("")
    lines.append(f"{entry[0]},{entry[1]}")
    lines.append(f"{exit_cell[0]},{exit_cell[1]}")
    lines.append(path)
    return "\n".join(lines) + "\n"


def write_maze(
    filename: str,
    grid: List[List[int]],
    entry: Tuple[int, int],
    exit_cell: Tuple[int, int],
    path: str,
) -> None:
    """Write a maze to a file.

    Raises:
        OutputError: If the data is invalid or the file cannot be written.
    """
    text = format_maze(grid, entry, exit_cell, path)
    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write(text)
    except OSError as error:
        raise OutputError(f"cannot write '{filename}': {error}")

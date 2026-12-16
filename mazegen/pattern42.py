PATTERN: tuple[str, ...] = (
    "X...XXX",
    "X.X...X",
    "XXX.XXX",
    "..X.X..",
    "..X.XXX",
)

PATTERN_WIDTH: int = len(PATTERN[0])
PATTERN_HEIGHT: int = len(PATTERN)


"""Return blocked cells (x, y) with the pattern"""


def pattern_cells(width: int, height: int) -> set[tuple[int, int]]:
    if width < PATTERN_WIDTH + 2 or height < PATTERN_HEIGHT + 2:
        return set()

    x0 = width // 2 - PATTERN_WIDTH // 2
    y0 = height // 2 - PATTERN_HEIGHT // 2

    cells: set[tuple[int, int]] = set()
    for dy, row in enumerate(PATTERN):
        for dx, char in enumerate(row):
            if char == "X":
                cells.add((x0 + dx, y0 + dy))
    return cells

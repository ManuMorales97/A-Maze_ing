"""PROVISIONAL generator used to test the viewer. It does not read config.txt."""

import random

WIDTH, HEIGHT = 20, 15
# dirección: (dx, dy, bit propio, bit del vecino)
DIRS = {"N": (0, -1, 1, 4), "E": (1, 0, 2, 8),
        "S": (0, 1, 4, 1), "W": (-1, 0, 8, 2)}
PATTERN = ["#...###", "#.....#", "###.###", "..#.#..", "..#.###"]


def main() -> None:
    """Generate a perfect maze, solve it and save it."""
    grid = [[15] * WIDTH for _ in range(HEIGHT)]
    left, top = (WIDTH - 7) // 2, (HEIGHT - 5) // 2
    visited = {(left + x, top + y)
               for y, row in enumerate(PATTERN)
               for x, char in enumerate(row) if char == "#"}
    start, end = (0, 0), (WIDTH - 1, HEIGHT - 1)
    visited.add(start)
    stack = [(start, "")]
    solution = ""
    while stack:
        (x, y), path = stack[-1]
        if (x, y) == end:
            solution = path
        options = [
            (name, x + dx, y + dy, own, other)
            for name, (dx, dy, own, other) in DIRS.items()
            if 0 <= x + dx < WIDTH and 0 <= y + dy < HEIGHT
            and (x + dx, y + dy) not in visited
        ]
        if not options:
            stack.pop()
            continue
        name, nx, ny, own, other = random.choice(options)
        grid[y][x] -= own
        grid[ny][nx] -= other
        visited.add((nx, ny))
        stack.append(((nx, ny), path + name))

    try:
        with open("maze.txt", "w", encoding="utf-8") as file:
            for row in grid:
                file.write("".join(f"{cell:X}" for cell in row) + "\n")
            file.write(f"\n0,0\n{end[0]},{end[1]}\n{solution}\n")
    except OSError as error:
        print(f"Error: {error}")
        return
    print("maze.txt creado")


if __name__ == "__main__":
    main()

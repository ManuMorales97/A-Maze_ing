from collections import deque
from typing import Deque, Dict, Optional, Tuple

from mazegen.maze import Maze, DELTA, LETTER

Coord = tuple[int, int]

def solve(maze:Maze, entry: Coord, exit_: Coord) -> str:
    """Return the shortest path from entry to exit as N/E/S/W letters."""
    came_from: dict[Coord, Optional[tuple[Coord, str]]] = {entry: None}
    queue: Deque[Coord] = deque([entry])

    while queue:
        current = queue.popleft()
        if current == exit_:
            break
        x, y = current
        walls = maze.grid[y][x]
        for bit, (dx, dy) in DELTA.items():
            if walls & bit:
                continue
            neighbor = (x + dx, y +dy)
            if neighbor not in came_from:
                came_from[neighbor] = (current, LETTER[bit])
                queue.append(neighbor)

    if exit_ not in came_from:
        raise ValueError(f"No path from {entry} to {exit_}")

    letters: list[str] = []
    cell = exit_
    while cell != entry:
        step = came_from[cell]
        assert step is not None
        cell, letter = step
        letters.append(letter)
    return "".join(reversed(letters))
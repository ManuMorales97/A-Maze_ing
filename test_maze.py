"""Generate a maze (DFS), solve it (BFS) and print it."""

from app.display import render_maze
from app.display import DEFAULT_42_COLOR
from mazegen.generator import MazeGenerator
from mazegen.solver import solve


def test_show_generated_maze() -> None:
    """Print a real maze with and without the shortest path."""
    maze = MazeGenerator(15, 11, perfect=True)
    maze.generate()
    path = solve(maze.grid, maze.entry, maze.exit)

    for show_path in (True, False):
        print(f"\nshow_path={show_path}")
        print(render_maze(
            maze.grid, maze.entry, maze.exit, path,
            show_path=show_path, color_42=DEFAULT_42_COLOR,
        ))

    print(f"BFS ({len(path)} pasos): {path}")
    assert path

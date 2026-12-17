"""Main program: python3 a_maze_ing.py config.txt"""

import sys

from app.config_parser import ConfigError, parse_config
from app.display import MazeData, run_menu
from app.output_writer import OutputError, write_maze
from mazegen import MazeGenerator


def new_maze(generator: MazeGenerator) -> MazeData:
    """"Generate a maze and pack it for the display."""
    generator.generate()
    print(f"Seed: {generator.seed}")
    return MazeData(generator.grid, generator.entry,
                    generator.exit, generator.solution)


def save(filename: str, maze: MazeData) -> None:
    """Write the maze, reporting errors without stopping."""
    try:
        write_maze(filename, maze.grid, maze.entry,
                   maze.exit_cell, maze.path)
    except OutputError as error:
        print(f"Error: {error}", file=sys.stderr)


def show_mlx(filename: str, generator: MazeGenerator) -> bool:
    """Open the MLX window. Return False if it is not avaliable."""
    try:
        from app.mlx_view import Viewer

        Viewer(filename,
               lambda: save(filename, new_maze(generator))).run()
    except (ImportError, OSError, ValueError, RuntimeError) as error:
        print(f"MLX not available: {error}", file=sys.stderr)
        return False
    return True


def main() -> int:
    """Read the config, generate the maze and display it."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    try:
        config = parse_config(sys.argv[1])
        generator = MazeGenerator(
            config.width, config.height, entry=config.entry,
            exit_=config.exit_, seed=config.seed, perfect=config.perfect
        )
        if not generator.has_42:
            print("Error: maze too small to draw the '42' pattern")
        first = new_maze(generator)
        write_maze(config.output_file, first.grid, first.entry,
                   first.exit_cell, first.path)
    except (ConfigError, ValueError, OutputError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if not show_mlx(config.output_file, generator):
        pending = [first]
        run_menu(
            lambda: pending.pop() if pending else new_maze(generator),
            lambda maze: save(config.output_file, maze)
        )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nBye!")

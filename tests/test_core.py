from collections import deque

import pytest

from mazegen import MazeGenerator
from mazegen.maze import (ALL_WALLS, DELTA, LETTER, OPPOSITE,
                          is_coherent, new_grid)
from mazegen.solver import solve

Coord = tuple[int, int]
Grid = list[list[int]]
BIT_OF = {letter: bit for bit, letter in LETTER.items()}
N_, E_, S_, W_ = (BIT_OF[c] for c in "NESW")

SIZES = [(2, 2), (5, 5), (10, 7), (20, 15), (1, 8), (8, 1)]
SEEDS = [0, 1, 42, 1234]
BOARD_SIZES = [(3, 3), (5, 5), (10, 7), (20, 15)]


def build(width: int, height: int, seed: int | None,
          entry: Coord = (0, 0), exit_: Coord | None = None) -> MazeGenerator:
    """Create and generate a perfect maze."""
    maze = MazeGenerator(width=width, height=height, entry=entry,
                         exit_=exit_, seed=seed, perfect=True)
    maze.generate()
    return maze


def open_neighbors(grid: Grid, x: int, y: int) -> list[Coord]:
    """Cells reachable from actual cell in one step (No walls in between)."""
    out: list[Coord] = []
    for bit, (dx, dy) in DELTA.items():
        nx, ny = x + dx, y + dy
        if (
            0 <= ny < len(grid)
            and 0 <= nx < len(grid[ny])
            and not (grid[y][x] & bit)
        ):
            out.append((nx, ny))
    return out


def bfs_distance(grid: Grid, start: Coord) -> dict[Coord, int]:
    """Distance to every cell (mini BFS just an extra check)"""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neigbor in open_neighbors(grid, *current):
            if neigbor not in dist:
                dist[neigbor] = dist[current] + 1
                queue.append(neigbor)
    return dist


"""Return an independent copy of the grid"""


def copy_grid(grid: Grid) -> Grid:
    return [row[:] for row in grid]


"""Test the perfect maze according to the subject"""


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize("seed", SEEDS)
class TestPerfectMaze:
    """The grid has a correct shape."""
    def test_dimensions(self, size: Coord, seed: int) -> None:
        width, height = size
        grid = build(width, height, seed).grid
        assert len(grid) == height
        assert all(len(row) == width for row in grid)
        assert all(0 <= v <= ALL_WALLS for row in grid for v in row)

    def test_outer_border_closed(self, size: Coord, seed: int) -> None:
        """The outer border are closed."""
        width, height = size
        grid = build(width, height, seed).grid
        for x in range(width):
            assert grid[0][x] & N_
            assert grid[height - 1][x] & S_
        for y in range(height):
            assert grid[y][0] & W_
            assert grid[y][width - 1] & E_

    def test_walls_are_coherent(self, size: Coord, seed: int) -> None:
        """Test both opposites walls are closed"""
        width, height = size
        grid = build(width, height, seed).grid
        for y in range(height):
            for x in range(width):
                for bit, (dx, dy) in DELTA.items():
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < width and 0 <= ny < height:
                        mine = bool(grid[y][x] & bit)
                        theirs = bool(grid[ny][nx] & OPPOSITE[bit])
                        assert mine == theirs, f"({x}, {y}) vs ({nx}, {ny})"

    def test_fully_connected(self, size: Coord, seed: int) -> None:
        """Test cells has at least 1 wall open"""
        width, height = size
        maze = build(width, height, seed)
        free = width * height - len(maze.blocked)
        assert len(bfs_distance(maze.grid, (0, 0))) == free

    def test_is_perfect_tree(self, size: Coord, seed: int) -> None:
        """The grid has no loops"""
        width, height = size
        maze = build(width, height, seed)
        passages = sum(
            (not c & E_) + (not c & S_) for row in maze.grid for c in row
        )
        assert passages == width * height - len(maze.blocked) - 1

    def test_no_3x3_open_area(self, size: Coord, seed: int) -> None:
        """Test if there is a cell with all his walls open."""
        width, height = size
        grid = build(width, height, seed).grid
        for y in range(height - 2):
            for x in range(width - 2):
                open_east = all(not grid[y + j][x + i] & E_
                                for j in range(3) for i in range(2))
                open_south = all(not grid[y + j][x + i] & S_
                                 for j in range(2) for i in range(3))
                assert not (open_east and open_south)

    def test_solution_valid_and_ahortest(self, size: Coord, seed: int) -> None:
        """Test BFS if it is the correct and shortest way"""
        width, height = size
        maze = build(width, height, seed)
        path = solve(maze.grid, maze.entry, maze.exit)
        x, y = maze.entry
        visited = [(x, y)]
        for letter in path:
            bit = BIT_OF[letter]
            assert not maze.grid[y][x] & bit, f"wall crossed at ({x}, {y})"
            dx, dy = DELTA[bit]
            x, y = x + dx, y + dy
            visited.append((x, y))
        assert (x, y) == maze.exit
        assert len(set(visited)) == len(visited)
        assert len(path) == bfs_distance(maze.grid, maze.entry)[maze.exit]


@pytest.mark.parametrize("seed", SEEDS)
def test_solution_with_custom_entry_and_exit(seed: int) -> None:
    """Entry/exit that are not the corners (also checks the default)"""
    maze = build(10, 6, seed, entry=(3, 2), exit_=(9, 0))
    path = solve(maze.grid, maze.entry, maze.exit)
    x, y = maze.entry
    for letter in path:
        dx, dy = DELTA[BIT_OF[letter]]
        x, y = x + dx, y + dy
    assert (x, y) == (9, 0)


def test_default_exit_is_bottom_rigth_corner() -> None:
    """Test the default exit at the bottom right corner"""
    maze = MazeGenerator(width=7, height=4)
    assert maze.entry == (0, 0)
    assert maze.exit == (6, 3)


class TestSeed:
    def test_same_seed_same_maze(self) -> None:
        """Compare two builds with exacly the same seed"""
        assert build(10, 5, 7).grid == build(10, 5, 7).grid

    def test_different_seed_different_maze(self) -> None:
        """Compare two builds with same grid but different seed"""
        assert build(10, 5, 7).grid != build(10, 5, 8).grid

    def test_generate_with_explicit_seed_is_reproducible(self) -> None:
        """Test that the copy from the build has the same explicit seed"""
        maze = build(15, 10, 1)
        maze.generate(seed=3)
        first = copy_grid(maze.grid)
        maze.generate(seed=3)
        assert maze.grid == first
        assert maze.seed == 3

    def test_regenerate_without_seed_changes_seed(self) -> None:
        """Test what happen if you call generate() without seed"""
        maze = build(15, 10, 1)
        old_seed = maze.seed
        maze.generate()
        assert maze.seed != old_seed

    def test_seed_is_stored_when_not_given(self) -> None:
        """Test if the MazeGenerator save your random seed as an int"""
        maze = MazeGenerator(width=5, height=5)
        assert isinstance(maze.seed, int)


class TestInvalidParams:
    @pytest.mark.parametrize("width,height", [(0, 5), (5, 0), (-3, 4)])
    def test_bad_size(self, width: int, height: int) -> None:
        """Test with sizes, that doesnt work for a perfect maze"""
        with pytest.raises(ValueError):
            MazeGenerator(width=width, height=height)

    @pytest.mark.parametrize("entry", [(9, 0), (0, 9), (-1, 0), (0, -1)])
    def test_entry_out_of_bounds(self, entry: Coord) -> None:
        """Test a maze with an entry out of the grid"""
        with pytest.raises(ValueError):
            MazeGenerator(width=5, height=5, entry=entry)

    @pytest.mark.parametrize("exit_", [(9, 0), (0, 9), (-1, 0), (0, -1)])
    def test_exit_out_of_bounds(self, exit_: Coord) -> None:
        """Test a maze with an exit out of the grid"""
        with pytest.raises(ValueError):
            MazeGenerator(width=5, height=5, exit_=exit_)

    def test_entry_equals_exit(self) -> None:
        """Test a maze with the entry equals the exit"""
        with pytest.raises(ValueError):
            MazeGenerator(width=5, height=5, entry=(2, 2), exit_=(2, 2))

    def test_1x1_has_no_valid_entry_exit(self) -> None:
        """Test a maze with 1x1 size"""
        with pytest.raises(ValueError):
            MazeGenerator(width=1, height=1)


class TestSolverAlone:
    def test_two_cells_open_east(self) -> None:
        """Solver tested on hand-made grid, without the generator."""
        grid = [[ALL_WALLS & ~E_, ALL_WALLS & ~W_]]
        assert solve(grid, (0, 0), (1, 0)) == "E"
        assert solve(grid, (1, 0), (0, 0)) == "W"

    def test_1_shape(self) -> None:
        grid = [
            [ALL_WALLS & ~E_, ALL_WALLS & ~W_ & ~S_],
            [ALL_WALLS, ALL_WALLS & ~N_],
        ]
        assert solve(grid, (0, 0), (1, 1)) == "ES"

    def test_picks_the_shortest_of_two_routes(self) -> None:
        grid = [
            [N_ | W_, N_ | E_],
            [S_ | W_, S_ | E_],
        ]
        path = solve(grid, (0, 0), (1, 1))
        assert len(path) == 2

    def test_entry_equals_exit_gives_empty_path(self) -> None:
        grid = new_grid(3, 3)
        assert solve(grid, (1, 1), (1, 1)) == ""

    def test_no_path_raises(self) -> None:
        grid = new_grid(3, 1)
        with pytest.raises(ValueError):
            solve(grid, (0, 0), (2, 0))


def build_board(width: int, height: int, seed: int) -> MazeGenerator:
    """Create and generate a non-perfect maze."""
    maze = MazeGenerator(width=width, height=height, seed=seed,
                         perfect=False)
    maze.generate()
    return maze


@pytest.mark.parametrize("size", BOARD_SIZES)
@pytest.mark.parametrize("seed", SEEDS)
class TestBoardMaze:
    """Test the non-perfect (Pac-Man) mode."""

    def test_coherent_and_connected(self, size: Coord, seed: int) -> None:
        """Walls match and every free cell is reachable."""
        maze = build_board(*size, seed)
        free = size[0] * size[1] - len(maze.blocked)
        assert is_coherent(maze.grid)
        assert len(bfs_distance(maze.grid, maze.entry)) == free

    def test_at_least_two_loops(self, size: Coord, seed: int) -> None:
        """A tree has free - 1 passages; each extra one is a loop."""
        maze = build_board(*size, seed)
        free = size[0] * size[1] - len(maze.blocked)
        passages = sum(
            (not c & E_) + (not c & S_) for row in maze.grid for c in row
        )
        assert passages - (free - 1) >= 2

    def test_dead_ends(self, size: Coord, seed: int) -> None:
        """Only the pockets of the 42 pattern may be dead ends."""
        maze = build_board(*size, seed)
        dead = sum(
            len(open_neighbors(maze.grid, x, y)) == 1
            for y in range(size[1])
            for x in range(size[0])
        )
        assert dead <= (3 if maze.blocked else 0)

    def test_corners_and_center_open(self, size: Coord, seed: int) -> None:
        """Corners and center are corridors."""
        width, height = size
        grid = build_board(width, height, seed).grid
        cells = [(0, 0), (width - 1, 0), (0, height - 1),
                 (width - 1, height - 1), (width // 2, height // 2)]
        for x, y in cells:
            assert len(open_neighbors(grid, x, y)) >= 2

    def test_pattern_stays_closed(self, size: Coord, seed: int) -> None:
        """Braiding never opens the 42 cells."""
        maze = build_board(*size, seed)
        assert all(maze.grid[y][x] == ALL_WALLS for x, y in maze.blocked)

    def test_no_3x3_open_area(self, size: Coord, seed: int) -> None:
        """No 3x3 block without inner walls."""
        width, height = size
        grid = build_board(width, height, seed).grid
        for y in range(height - 2):
            for x in range(width - 2):
                open_east = all(not grid[y + j][x + i] & E_
                                for j in range(3) for i in range(2))
                open_south = all(not grid[y + j][x + i] & S_
                                 for j in range(2) for i in range(3))
                assert not (open_east and open_south)

    def test_same_seed_same_board(self, size: Coord, seed: int) -> None:
        """The seed reproduces the board."""
        assert build_board(*size, seed).grid == build_board(*size, seed).grid


def test_board_too_small_raises() -> None:
    """A 2x2 maze cannot have two loops."""
    maze = MazeGenerator(width=2, height=2)
    with pytest.raises(ValueError):
        maze.generate()

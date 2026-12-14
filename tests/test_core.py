from collections import deque

import pytest

from mazegen import MazeGenerator
from mazegen.maze import ALL_WALLS, DELTA, LETTER, OPPOSITE, new_grid
from mazegen.solver import solve

Coord = tuple[int, int]
Grid = list[list[int]]
BIT_OF = {letter: bit for bit, letter in LETTER.items()}
N_, E_, S_, W_ = (BIT_OF[c] for c in "NESW")

SIZES = [(2, 2), (5, 5), (10, 7), (20, 15), (1, 8), (8, 1)]
SEEDS = [0, 1, 42, 1234]


def build(width: int, heigth: int, seed: int | None,
          entry: Coord = (0, 0), exit_: Coord | None = None) -> MazeGenerator:
    """Create and generate a perfect maze."""
    maze = MazeGenerator(width=width, heigth=heigth, entry=entry,
                         exit_=exit_, seed=seed, perfect=True)
    maze.generate()
    return maze


def open_neighbors(grid: Grid, x: int, y: int):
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
        width, heigth = size
        grid = build(width, heigth, seed).grid
        assert len(grid) == heigth
        assert all(len(row) == width for row in grid)
        assert all(0 <= v <= ALL_WALLS for row in grid for v in row)

    def test_outer_border_closed(self, size: Coord, seed: int) -> None:
        """The outer border are closed."""
        width, heigth = size
        grid = build(width, heigth, seed).grid
        for x in range(width):
            assert grid[0][x] & N_
            assert grid[heigth - 1][x] & S_
        for y in range(heigth):
            assert grid[y][0] & W_
            assert grid[y][width - 1] & E_

    def test_walls_are_coherent(self, size: Coord, seed: int) -> None:
        """Test both opposites walls are closed"""
        width, heigth = size
        grid = build(width, heigth, seed).grid
        for y in range(heigth):
            for x in range(width):
                for bit, (dx, dy) in DELTA.items():
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < width and 0 <= ny < heigth:
                        mine = bool(grid[y][x] & bit)
                        theirs = bool(grid[ny][nx] & OPPOSITE[bit])
                        assert mine == theirs, f"({x}, {y}) vs ({nx}, {ny})"

    def test_fully_connected(self, size: Coord, seed: int) -> None:
        """Test cells has at least 1 wall open"""
        width, heigth = size
        grid = build(width, heigth, seed).grid
        assert len(bfs_distance(grid, (0, 0))) == width * heigth

    def test_is_perfect_tree(self, size: Coord, seed: int) -> None:
        """The grid has no loops"""
        width, heigth = size
        grid = build(width, heigth, seed).grid
        passages = sum(
            (not c & E_) + (not c & S_) for row in grid for c in row
        )
        assert passages == width * heigth - 1

    def test_no_3x3_open_area(self, size: Coord, seed: int) -> None:
        """Test if there is a cell with all his walls open."""
        width, heigth = size
        grid = build(width, heigth, seed).grid
        for y in range(heigth - 2):
            for x in range(width - 2):
                open_east = all(not grid[y + j][x + i] & E_
                                for j in range(3) for i in range(2))
                open_south = all(not grid[y + j][x + i] & S_
                                 for j in range(2) for i in range(3))
                assert not (open_east and open_south)

    def test_solution_valid_and_ahortest(self, size: Coord, seed: int) -> None:
        """Test BFS if it is the correct and shortest way"""
        width, heigth = size
        maze = build(width, heigth, seed)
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
    maze = MazeGenerator(width=7, heigth=4)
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
        maze = MazeGenerator(width=5, heigth=5)
        assert isinstance(maze.seed, int)


class TestInvalidParams:
    @pytest.mark.parametrize("width,heigth", [(0, 5), (5, 0), (-3, 4)])
    def test_bad_size(self, width: int, heigth: int) -> None:
        """Test with sizes, that doesnt work for a perfect maze"""
        with pytest.raises(ValueError):
            MazeGenerator(width=width, heigth=heigth)

    @pytest.mark.parametrize("entry", [(9, 0), (0, 9), (-1, 0), (0, -1)])
    def test_entry_out_of_bounds(self, entry: Coord) -> None:
        """Test a maze with an entry out of the grid"""
        with pytest.raises(ValueError):
            MazeGenerator(width=5, heigth=5, entry=entry)

    @pytest.mark.parametrize("exit_", [(9, 0), (0, 9), (-1, 0), (0, -1)])
    def test_exit_out_of_bounds(self, exit_: Coord) -> None:
        """Test a maze with an exit out of the grid"""
        with pytest.raises(ValueError):
            MazeGenerator(width=5, heigth=5, exit_=exit_)

    def test_entry_equals_exit(self) -> None:
        """Test a maze with the entry equals the exit"""
        with pytest.raises(ValueError):
            MazeGenerator(width=5, heigth=5, entry=(2, 2), exit_=(2, 2))

    def test_1x1_has_no_valid_entry_exit(self) -> None:
        """Test a maze with 1x1 size"""
        with pytest.raises(ValueError):
            MazeGenerator(width=1, heigth=1)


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

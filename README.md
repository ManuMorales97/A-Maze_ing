*This project has been created as part of the 42 curriculum by manmoral, mramos-r.*

# A-Maze-ing

## Table of contents

1. [Description](#description)
2. [Features](#features)
3. [Instructions](#instructions)
4. [Configuration file](#configuration-file)
5. [Output file](#output-file)
6. [Maze generation algorithm](#maze-generation-algorithm)
7. [Visual representation](#visual-representation)
8. [Reusable module: mazegen](#reusable-module-mazegen)
9. [Project structure](#project-structure)
10. [Team and project management](#team-and-project-management)
11. [Resources](#resources)

## Description

A-Maze-ing is a maze generator written in Python. It reads a plain text
configuration file, generates a random maze, writes it to a file using one
hexadecimal digit per cell and displays it together with its shortest path.

The goal of the project is to practise graph algorithms, controlled
randomness, error handling and code reuse: the generation logic lives in an
independent package, `mazegen`, that can be installed with `pip` in a later
project.

The program offers two kinds of maze:

| Mode | Setting | Result |
|------|---------|--------|
| Perfect | `PERFECT=True` | Exactly one path between any two cells, no loops |
| Board | `PERFECT=False` | A Pac-Man-like board with loops and rare dead ends |

## Features

- Reproducible generation through a seed.
- A visible "42" drawn with fully closed cells.
- No open areas of 3x3 cells.
- Shortest path between entry and exit.
- MLX window with themes, custom entry and exit images and an animated
  character that walks the path.
- Terminal rendering with colours when MLX is not available.
- Clear error messages for invalid configurations.

## Instructions

### Requirements

- Python 3.10 or later.
- MLX (`mlx-2.2`) and Pillow for the graphical window.

Run every command from the repository root, since the images are loaded from
the `assets/` folder.

### Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
pip install pillow ~/Downloads/mlx-2.2/ubuntu/mlx-2.2-py3-none-any.whl
```

The last command expects the MLX folder inside `~/Downloads`. Change the path
if it is somewhere else.

### Execution

```bash
make run
```

or, with any configuration file:

```bash
python3 a_maze_ing.py config.txt
```

The seed of each maze is printed in the terminal.

### Makefile rules

| Rule | Action |
|------|--------|
| `make install` | Install the development tools |
| `make run` | Run the program with `config.txt` |
| `make debug` | Run it with the Python debugger (`pdb`) |
| `make lint` | Run `flake8` and `mypy` with the mandatory flags |
| `make lint-strict` | Run `flake8` and `mypy --strict` |
| `make clean` | Remove caches and build folders |

### Tests

Install `pytest` if it is not already in the environment, then run the unit
tests from the repository root:

```bash
pip install pytest
python3 -m pytest -v
```

The tests cover the generator, the solver, the configuration parser, the
output writer and the terminal display.

### Checking the generated mazes

`maze_analyzer.py`, provided with the subject, checks the output file: wall
coherence and whether the maze is perfect or a playable Pac-Man board. It is
not part of this repository. Save it anywhere (for example the Desktop) and
set its path once:

```bash
ANALYZER=~/Desktop/maze_analyzer.py
```

Run the program and the analyzer from the repository root. Each run opens the
viewer: quit it with `ESC` (MLX) or option `5` (terminal) before running the
analyzer.

**1. Perfect maze (`PERFECT=True`)**

```bash
sed -e 's/^PERFECT=.*/PERFECT=True/' \
    -e 's|^OUTPUT_FILE=.*|OUTPUT_FILE=/tmp/maze_perfect.txt|' \
    config.txt > /tmp/config_perfect.txt
python3 a_maze_ing.py /tmp/config_perfect.txt
python3 $ANALYZER /tmp/maze_perfect.txt
```

Expected: `Wall coherence: OK` and `Verdict: PERFECT maze`.

**2. Playable board (`PERFECT=False`, the default)**

```bash
sed -e 's/^PERFECT=.*/PERFECT=False/' \
    -e 's|^OUTPUT_FILE=.*|OUTPUT_FILE=/tmp/maze_board.txt|' \
    config.txt > /tmp/config_board.txt
python3 a_maze_ing.py /tmp/config_board.txt
python3 $ANALYZER /tmp/maze_board.txt
```

Expected: `Wall coherence: OK` and `Verdict: Pac-Man-USABLE`.

**3. Optional: no dead-end bonus**

```bash
python3 $ANALYZER /tmp/maze_board.txt --max-dead-ends 0
```

The verdict says `bonus-grade` only if the board has no real dead end.

## Configuration file

The file contains one `KEY=VALUE` pair per line. Lines starting with `#` are
comments and are ignored.

| Key | Required | Format | Description |
|-----|----------|--------|-------------|
| `WIDTH` | yes | integer, at least 1 | Number of columns |
| `HEIGHT` | yes | integer, at least 1 | Number of rows |
| `ENTRY` | yes | `x,y` | Entry cell |
| `EXIT` | yes | `x,y` | Exit cell |
| `OUTPUT_FILE` | yes | filename | Where the maze is saved |
| `PERFECT` | yes | `True` or `False` | Maze mode |
| `SEED` | no | integer | Seed of the first maze |

Default `config.txt`:

```ini
# A-Maze-ing default configuration
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

Coordinates start at `(0,0)`, the top-left cell. `x` grows to the East and `y`
to the South.

### Error handling

The program stops with a message, without a traceback, when:

- the file cannot be read or a mandatory key is missing;
- a value has the wrong format;
- entry or exit are equal, outside the maze or on the "42" pattern;
- the maze is too small for the requested mode.

If the maze is too small to hold the "42" (less than 9x7), a message is printed
and the maze is generated without it.

## Output file

Each cell is one hexadecimal digit, where a bit set to 1 means a closed wall:

| Bit | Value | Wall |
|-----|-------|------|
| 0 | 1 | North |
| 1 | 2 | East |
| 2 | 4 | South |
| 3 | 8 | West |

For example, `A` (binary `1010`) has its East and West walls closed, and `F` is
a fully closed cell.

Rows are written one per line. After an empty line come the entry, the exit and
the shortest path using the letters `N`, `E`, `S` and `W`.

The result can be checked with the script provided with the subject:

```bash
python3 maze_analyzer.py maze.txt
```

## Maze generation algorithm

### Step 1: randomised depth-first search

Also known as the recursive backtracker.

1. Start at the entry with every wall closed.
2. Pick a random unvisited neighbour, open the wall and move to it.
3. If there is no unvisited neighbour, go back to the previous cell.
4. Stop when the stack is empty.

The cells of the "42" are never visited, so they stay closed. The result is a
spanning tree of the free cells, which is a perfect maze.

### Step 2: braiding (only when `PERFECT=False`)

1. Find the dead ends, the cells with a single opening.
2. Open one more wall in each, preferably towards another dead end.
3. Undo the opening if it creates a 3x3 open area.
4. Make sure that at least two walls were opened, so there are two loops.

The shape of the "42" leaves three pockets with a single possible exit, so
three dead ends remain when the pattern is drawn.

### Step 3: shortest path

A breadth-first search (BFS) explores the maze level by level from the entry.
The first time it reaches the exit, the path is the shortest one.

### Why we chose this algorithm

- It produces a perfect maze by construction, with no extra checks.
- It creates long, winding corridors.
- The same code serves both modes: the board is the perfect maze plus braiding.
- It is easy to explain and test.
- An explicit stack avoids Python's recursion limit on large mazes.

## Visual representation

### MLX window

| Key | Action |
|-----|--------|
| `R` | Generate a new maze and save it |
| `P` | Show or hide the shortest path |
| `C` | Change the colour theme (walls and "42") |
| `ESC` | Quit |

The window shows a legend with these keys, four colour themes, an image for the
entry and the exit, and a character that walks along the solution.

### Terminal

If MLX cannot be loaded, the program draws the maze in the terminal:

| Option | Action |
|--------|--------|
| `1` | Generate a new maze |
| `2` | Show or hide the shortest path |
| `3` | Change the wall colour |
| `4` | Change the "42" colour |
| `5` | Quit |

## Reusable module: mazegen

All the generation logic is inside the `mazegen` package. It does not print,
read configuration files or depend on any graphical library, so another project
can use it directly. The entry point is the `MazeGenerator` class.

### Installation

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

To build the package again from the sources:

```bash
pip install build
python3 -m build
```

The new `.whl` and `.tar.gz` files are created in `dist/`.

### Basic example

```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=20, height=15)
gen.generate()

for row in gen.grid:
    print(row)
print(gen.solution)
```

### Custom parameters

```python
gen = MazeGenerator(width=30, height=20, entry=(0, 0),
                    exit_=(29, 19), seed=42, perfect=True)
gen.generate()          # uses seed 42
gen.generate()          # new random seed
gen.generate(seed=42)   # same maze as the first one
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `width`, `height` | required | Size in cells |
| `entry` | `(0, 0)` | Entry cell |
| `exit_` | bottom-right cell | Exit cell |
| `seed` | random | Seed for reproducibility |
| `perfect` | `False` | Maze mode |

Invalid parameters raise `ValueError`.

### Accessing the maze and its solution

| Attribute | Content |
|-----------|---------|
| `gen.grid[y][x]` | Closed walls of a cell, as bits |
| `gen.solution` | Shortest path as a string of `N`, `E`, `S`, `W` |
| `gen.entry`, `gen.exit` | Entry and exit used |
| `gen.seed` | Seed of the current maze |
| `gen.blocked` | Cells of the "42" pattern |
| `gen.has_42` | `False` if the pattern did not fit |

```python
from mazegen.maze import N

if gen.grid[0][0] & N:
    print("The top-left cell has its north wall closed")
```

### License

The terms for reuse and distribution are in [LICENSE.md](LICENSE.md).

## Project structure

```text
.
├── a_maze_ing.py          Main program
├── config.txt             Default configuration
├── app/
│   ├── config_parser.py   Reads and validates the configuration
│   ├── output_writer.py   Writes the hexadecimal file
│   ├── display.py         Terminal rendering and menu
│   └── mlx_view.py        MLX window
├── mazegen/
│   ├── maze.py            Walls, directions and grid helpers
│   ├── generator.py       MazeGenerator class
│   ├── algorithms.py      DFS and braiding
│   ├── solver.py          BFS shortest path
│   └── pattern42.py       "42" pattern
├── assets/                Images used by the window
├── tests/                 Unit tests
├── Makefile
├── pyproject.toml         Package configuration
└── LICENSE.md
```

## Team and project management

### Roles

**manmoral: maze core and packaging**

- Data model: cells, walls and coordinates.
- `MazeGenerator` class, parameter validation and seed handling.
- DFS generation, braiding and BFS solver.
- "42" pattern and its integration.
- Core tests and the `mazegen` pip package.

**mramos-r: application and user side**

- Configuration file parser and its error messages.
- Hexadecimal output writer.
- Terminal rendering, colours and interactive menu.
- Tests for the parser, the writer and the display.
- License of the project.

**Shared:** agreeing on the interface between both parts, the main program, the
MLX viewer, integration and final checks.

### Planning

Before writing code, we created a rules file with the requirements the project
had to meet, and we followed it until the end. It defined:

- the coordinate system and the wall encoding;
- the public interface of `MazeGenerator`;
- the functions of the application side;
- which errors each part had to raise;
- one Git branch and separate folders for each person.

This let us work in parallel: the application could be developed against a
placeholder generator while the real one was being written.

| Phase | Work |
|-------|------|
| 1 | Rules file and division of tasks |
| 2 | Data model, generator skeleton, DFS and BFS |
| 3 | Configuration parser, output writer and terminal display |
| 4 | "42" pattern, board mode and tests |
| 5 | Integration, MLX viewer, lint and packaging |

**How it evolved:** the plan started with the two parts separated, and most
adjustments came when joining them, mainly names that did not match between
modules. The MLX window then grew with themes, images, an animated path and a
legend.

### What worked well

- The shared rules file gave both parts the same interface.
- Keeping `mazegen` independent made it easy to test and package.
- Automated tests over several sizes and seeds found bugs early.

### What could be improved

- Check the names of parameters and attributes together more often.
- Integrate both branches earlier.
- Redesign the "42" handling to remove its three dead ends.
- Install MLX from the Makefile.
- Add other generation algorithms.

### Tools

- Git, with separate branches.
- `venv`, `make`, `flake8`, `mypy`, `pytest` and `build`.
- MLX and Pillow for the graphical window.
- Claude as AI assistant.

## Resources

### References

- [Maze generation algorithms](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Depth-first search](https://en.wikipedia.org/wiki/Depth-first_search)
- [Breadth-first search](https://en.wikipedia.org/wiki/Breadth-first_search)
- [Spanning trees](https://en.wikipedia.org/wiki/Spanning_tree)
- [Python `random` module](https://docs.python.org/3/library/random.html)
- [Packaging Python projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Pillow documentation](https://pillow.readthedocs.io/)

### Use of AI

We used Claude as a support tool for these tasks:

| Part | Use |
|------|-----|
| `pattern42.py`, `generator.py` | Review and fixes |
| `algorithms.py` | Writing and debugging the braiding code |
| `tests/test_core.py` | Tests for the board mode and fixing failures |
| `a_maze_ing.py` | Writing the main program |
| `mlx_view.py` | Key legend, regeneration and typing fixes |
| Tooling | `flake8` and `mypy` errors and packaging setup |
| `README.md` | Drafting this document |
| `config_parser.py` | Validation and data structure |
| `display.py` | Drawing the maze |
| `output_writer.py` | Error control whenever a maze can not be created |

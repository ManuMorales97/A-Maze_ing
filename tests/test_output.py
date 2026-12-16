"""Tests for app.output_writer."""

from pathlib import Path

import pytest

from app.output_writer import OutputError, format_maze, write_maze

GRID = [
    [0xD, 0x5, 0x3],
    [0x9, 0x7, 0xA],
    [0xC, 0x5, 0x6],
]
EXPECTED = "D53\n97A\nC56\n\n0,0\n2,2\nSESE\n"


def test_format_maze_matches_expected() -> None:
    """The toy maze produces the exact expected text."""
    assert format_maze(GRID, (0, 0), (2, 2), "SESE") == EXPECTED


def test_every_line_ends_with_newline() -> None:
    """The output ends with a newline."""
    assert format_maze(GRID, (0, 0), (2, 2), "SESE").endswith("\n")


def test_hex_is_uppercase() -> None:
    """Digits A-F are written in uppercase."""
    assert format_maze([[10, 11, 15]], (0, 0), (2, 0), "EE") == (
        "ABF\n\n0,0\n2,0\nEE\n"
    )


def test_write_maze_creates_file(tmp_path: Path) -> None:
    """write_maze writes the exact content to disk."""
    target = tmp_path / "maze.txt"
    write_maze(str(target), GRID, (0, 0), (2, 2), "SESE")
    assert target.read_text(encoding="utf-8") == EXPECTED


def test_write_maze_bad_path(tmp_path: Path) -> None:
    """An unwritable path raises OutputError."""
    bad = tmp_path / "no_such_dir" / "maze.txt"
    with pytest.raises(OutputError):
        write_maze(str(bad), GRID, (0, 0), (2, 2), "SESE")


def test_cell_out_of_range() -> None:
    """A value above 15 would print two digits, so it is rejected."""
    with pytest.raises(OutputError, match="expected 0-15"):
        format_maze([[16]], (0, 0), (0, 0), "")


def test_invalid_path_letter() -> None:
    """Unknown path letters are rejected."""
    with pytest.raises(OutputError, match="invalid path"):
        format_maze(GRID, (0, 0), (2, 2), "SXE")


def test_ragged_grid() -> None:
    """Rows of different length are rejected."""
    with pytest.raises(OutputError, match="expected 3"):
        format_maze([[1, 2, 3], [1, 2]], (0, 0), (2, 0), "")

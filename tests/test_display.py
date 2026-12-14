"""Tests for app.display."""

import pytest

from app.display import (
    OPEN,
    PATH_COLOR,
    WALL,
    WALL_COLORS,
    _next_42_color,
    build_canvas,
    render_maze,
)

GRID = [
    [0xD, 0x5, 0x3],
    [0x9, 0x7, 0xA],
    [0xC, 0x5, 0x6],
]


def test_canvas_size() -> None:
    """A 3x3 maze gives a 7x7 canvas."""
    canvas = build_canvas(GRID, (0, 0), (2, 2), "", False)
    assert len(canvas) == 7
    assert all(len(row) == 7 for row in canvas)


def test_wall_and_open_tiles() -> None:
    """Cell (0,0) has value D: east side open, south closed."""
    canvas = build_canvas(GRID, (0, 0), (2, 2), "", False)
    assert canvas[1][2] == OPEN
    assert canvas[2][1] == WALL


def test_path_can_be_hidden() -> None:
    """The path colour only appears when show_path is True."""
    shown = render_maze(GRID, (0, 0), (2, 2), "E", show_path=True)
    hidden = render_maze(GRID, (0, 0), (2, 2), "E", show_path=False)
    assert f"\033[48;5;{PATH_COLOR}m" in shown
    assert f"\033[48;5;{PATH_COLOR}m" not in hidden


def test_42_uses_256_colour_ansi_background() -> None:
    grid = [
        [0xD, 0x5, 0x3],
        [0x9, 0xF, 0xA],
        [0xC, 0x5, 0x6],
    ]
    rendered = render_maze(
        grid, (0, 0), (2, 2), "", show_path=False, color_42=208
    )
    assert "\033[48;5;208m" in rendered


def test_42_colour_cycles_through_wall_palette() -> None:
    assert [_next_42_color(color) for color in WALL_COLORS] == (
        WALL_COLORS[1:] + WALL_COLORS[:1]
    )


def test_unknown_path_letter() -> None:
    """An unknown letter raises instead of being ignored."""
    with pytest.raises(ValueError, match="invalid path letter"):
        build_canvas(GRID, (0, 0), (2, 2), "EX", True)


def test_path_leaving_maze() -> None:
    """A path that walks out of the grid raises."""
    with pytest.raises(ValueError, match="leaves the maze"):
        build_canvas(GRID, (0, 0), (2, 2), "W", True)

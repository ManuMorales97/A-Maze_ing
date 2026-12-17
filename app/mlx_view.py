"""MLX viewer for the A-Maze-ing output file.

Usage: python3 mlx_view.py maze.txt
Keys: P path, C colors, R reload file, ESC exit.
"""

import sys
from typing import Any, Callable, NamedTuple
from PIL import Image, ImageDraw, ImageFont
import time

from mlx import Mlx

WIN_W, WIN_H, MARGIN = 1600, 1200, 30
LEGEND_H = 100
LEGEND = ("R: nuevo laberinto   |   P: mostrar/ocultar camino   |   "
          "C: cambiar colores   |   ESC: salir")
NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
KEY_ESC, KEY_C, KEY_P, KEY_R = 65307, 99, 112, 114
STEPS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


class Theme(NamedTuple):
    """0xRRGGBB colors used by the viewer."""

    background: int
    wall: tuple[int, ...]  # franjas de arriba abajo
    pattern: int
    path: int
    entry: int
    exit: int


PRIDE = (0xE40303, 0xFF8C00, 0xFFED00, 0x008026, 0x004DFF, 0x750787)

THEMES = [
    Theme(0x121212, PRIDE, 0xFFFFFF, 0xFFFFFF, 0x5BCEFA, 0xF5A9B8),
    Theme(0x1E1E2E, (0xCDD6F4,), 0x585B70, 0xF9E2AF, 0xA6E3A1, 0xF38BA8),
    Theme(0x0B132B, (0x5BC0BE,), 0x3A506B, 0xFFD166, 0x06D6A0, 0xEF476F),
    Theme(0xF4F1DE, (0x3D405B,), 0xE07A5F, 0xF2CC8F, 0x81B29A, 0xBC4749),
]


class Maze(NamedTuple):
    """Maze read from the output file."""

    grid: list[list[int]]
    entry: tuple[int, int]
    exit: tuple[int, int]
    path: str


def load_maze(filename: str) -> Maze:
    """Read and validate the maze hexadecimal file."""
    with open(filename, encoding="utf-8") as file:
        top, bottom = file.read().split("\n\n", 1)
    grid = [[int(char, 16) for char in row] for row in top.split()]
    if not grid or any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("filas vacías o de distinto tamaño")
    start, end, path = bottom.split()[:3]
    sx, sy = (int(value) for value in start.split(","))
    ex, ey = (int(value) for value in end.split(","))
    return Maze(grid, (sx, sy), (ex, ey), path)


class Viewer:
    """MLX window that draws the maze in an image."""

    def __init__(self, filename: str,
                 regenerate: Callable[[], None] | None = None) -> None:
        """Load the maze and create the window and image."""
        self.regenerate = regenerate
        self.filename = filename
        self.maze = load_maze(filename)
        self.theme = 0
        self.show_path = True
        self.mlx = Mlx()
        self.ptr = self.mlx.mlx_init()
        self.entry_img = self.load_photo("assets/entry.jpg")
        self.exit_img = self.load_photo("assets/exit.jpg")
        self.poop_img = Image.open(
            "assets/poop.png"
        ).convert("RGBA")
        self.photo_cache: dict[str, dict[int, Any]] = {
            "entry": {},
            "exit": {}
        }
        self.animation_duration = 5.0
        self.animation_start = time.monotonic()
        self.path_steps = 0
        self.animation_finished = False
        if not self.ptr:
            raise RuntimeError("no se pudo iniciar MLX")
        self.win = self.mlx.mlx_new_window(
            self.ptr, WIN_W, WIN_H + LEGEND_H, "A-Maze-ing")
        self.img = self.mlx.mlx_new_image(self.ptr, WIN_W, WIN_H)
        if not self.win or not self.img:
            raise RuntimeError("no se pudo crear la ventana o la imagen")
        data = self.mlx.mlx_get_data_addr(self.img)
        self.data, bpp, self.line, self.endian = data
        self.bytes_pp = bpp // 8
        mask = Image.new("L", (WIN_W, LEGEND_H), 0)
        ImageDraw.Draw(mask).text(
            (MARGIN, 8), LEGEND, fill=255,
            font=ImageFont.load_default(size=22))
        mask_data = mask.tobytes()
        self.legend_pixels = [
            (x, y)
            for y in range(LEGEND_H)
            for x in range(WIN_W)
            if mask_data[y * WIN_W + x] > 100
        ]

    def rect(self, x: int, y: int, w: int, h: int, color: int) -> None:
        """Draw a rectangle by writing one row at a time to the image."""
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, WIN_W), min(y + h, WIN_H)
        if x1 <= x0 or y1 <= y0:
            return
        if self.endian == 0:
            pixel = color.to_bytes(3, "little") + b"\xff"
        else:
            pixel = b"\xff" + color.to_bytes(3, "big")
        row = pixel * (x1 - x0)
        for py in range(y0, y1):
            start = py * self.line + x0 * self.bytes_pp
            self.data[start:start + len(row)] = row

    def wall(self, x: int, y: int, w: int, h: int,
             top: int, height: int) -> None:
        """Draw a wall whose color depends on the height of each row."""
        colors = THEMES[self.theme].wall
        for py in range(y, y + h):
            band = (py - top) * len(colors) // height
            band = min(max(band, 0), len(colors) - 1)
            self.rect(x, py, w, 1, colors[band])

    def render(self) -> None:
        """Draw the background, 42 pattern, path, entry, exit and walls."""
        theme = THEMES[self.theme]
        grid = self.maze.grid
        cols, rows = len(grid[0]), len(grid)
        area_h = WIN_H - LEGEND_H
        size = min((WIN_W - 2 * MARGIN) // cols,
                   (area_h - 2 * MARGIN) // rows)
        thick = max(3, size // 5)
        left = (WIN_W - cols * size) // 2
        top = (area_h - rows * size) // 2
        self.rect(0, 0, WIN_W, WIN_H, theme.background)

        for y, cells in enumerate(grid):
            for x, value in enumerate(cells):
                if value == 15:
                    self.rect(left + x * size, top + y * size,
                              size, size, theme.pattern)

        if self.show_path:
            x, y = self.maze.entry
            width = max(2, size // 4)
            off = (size - width) // 2

            visible_path = self.maze.path[:self.path_steps]

            for step in visible_path:
                dx, dy = STEPS[step]
                nx, ny = x + dx, y + dy

                self.rect(
                    left + min(x, nx) * size + off,
                    top + min(y, ny) * size + off,
                    abs(dx) * size + width,
                    abs(dy) * size + width,
                    theme.path
                )
                x, y = nx, ny
        # ENTRY
        ex, ey = self.maze.entry

        self.draw_photo(
            "entry", self.entry_img,
            left + ex * size, top + ey * size, size
        )

        # EXIT
        xx, xy = self.maze.exit

        self.draw_photo(
            "exit", self.exit_img,
            left + xx * size, top + xy * size, size
        )

        half = thick // 2
        flag = (top - half, rows * size + thick)
        for y, cells in enumerate(grid):
            for x, value in enumerate(cells):
                px = left + x * size - half
                py = top + y * size - half
                if value & NORTH:
                    self.wall(px, py, size + thick, thick, *flag)
                if value & SOUTH:
                    self.wall(px, py + size, size + thick, thick, *flag)
                if value & WEST:
                    self.wall(px, py, thick, size + thick, *flag)
                if value & EAST:
                    self.wall(px + size, py, thick, size + thick, *flag)

        if self.path_steps > 0 and not self.animation_finished:
            cx, cy = self.get_character_position()

            self.draw_character(
                left + cx * size,
                top + cy * size,
                size
            )
        for x, y in self.legend_pixels:
            self.rect(x, area_h + y, 1, 1, theme.wall[0])
        self.mlx.mlx_put_image_to_window(self.ptr, self.win, self.img, 0, 0)

    def on_key(self, key: int, _: Any) -> None:
        """Handle keyboard input."""
        if key == KEY_ESC:
            self.on_close(None)
            return
        if key == KEY_P:
            self.show_path = not self.show_path
        elif key == KEY_C:
            self.theme = (self.theme + 1) % len(THEMES)
        elif key == KEY_R:
            try:
                if self.regenerate:
                    self.regenerate()
                self.maze = load_maze(self.filename)

                self.path_steps = 0
                self.animation_finished = False
                self.animation_start = time.monotonic()

            except (OSError, ValueError) as error:
                print(f"Error al recargar: {error}", file=sys.stderr)
        self.render()

    def on_expose(self, _: Any) -> None:
        """Redraw the window when it is exposed."""
        self.render()

    def on_close(self, _: Any) -> None:
        """Exit the event loop."""
        self.mlx.mlx_loop_exit(self.ptr)

    def run(self) -> None:
        """Register events, enter the event loop and release resources."""
        self.mlx.mlx_key_hook(self.win, self.on_key, None)
        self.mlx.mlx_expose_hook(self.win, self.on_expose, None)
        self.mlx.mlx_hook(self.win, 33, 0, self.on_close, None)
        self.mlx.mlx_loop_hook(
            self.ptr,
            self.update_animation,
            None
        )
        try:
            self.mlx.mlx_loop(self.ptr)
        finally:
            self.mlx.mlx_destroy_image(self.ptr, self.img)
            self.mlx.mlx_destroy_window(self.ptr, self.win)
            self.mlx.mlx_release(self.ptr)

    def load_photo(self, filename: str) -> Image.Image:
        """Load and prepare a photo for use in the viewer."""
        try:
            image = Image.open(filename).convert("RGB")
            return image
        except (OSError, ValueError) as error:
            raise RuntimeError(
                f"Can´t load the photo {filename}: {error}"
            ) from error

    def draw_photo(self, name: str, image: Image.Image,
                   x: int, y: int, size: int) -> None:
        """Draw a resized photo."""

        cache = self.photo_cache[name]
        if size not in cache:
            resized = image.resize((size, size))
            cache[size] = resized.load()

        pixels = cache[size]
        for py in range(size):
            for px in range(size):
                r, g, b = pixels[px, py]
                color = (r << 16) | (g << 8) | b
                self.rect(x + px, y + py, 1, 1, color)

    def draw_character(self, x: int, y: int, size: int) -> None:
        """Draw the character over the maze."""
        data = self.poop_img.resize((size, size)).tobytes()

        for py in range(size):
            for px in range(size):
                i = (py * size + px) * 4
                r, g, b, a = data[i:i + 4]
                if a < 128:
                    continue
                color = (r << 16) | (g << 8) | b
                self.rect(x + px, y + py, 1, 1, color)

    def get_character_position(self) -> tuple[int, int]:
        """Calculate the character position along the path."""
        x, y = self.maze.entry
        for step in self.maze.path[:self.path_steps]:
            dx, dy = STEPS[step]
            x += dx
            y += dy
        return x, y

    def update_animation(self, _: Any) -> None:
        """Update the progress of the path animation."""

        if self.animation_finished:
            return

        elapsed = time.monotonic() - self.animation_start

        progress = min(elapsed / self.animation_duration, 1.0)

        total_steps = len(self.maze.path)

        new_steps = int(total_steps * progress)

        if new_steps != self.path_steps:
            self.path_steps = new_steps
            self.render()

        if progress >= 1.0:
            self.path_steps = total_steps
            self.animation_finished = True
            self.render()


def main() -> int:
    """Application entry point."""
    if len(sys.argv) != 2:
        print("Uso: python3 mlx_view.py maze.txt", file=sys.stderr)
        return 1
    try:
        Viewer(sys.argv[1]).run()
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Read the maze configuration file."""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple


class ConfigError(Exception):
    """Raised when the configuration file is missing or invalid."""


REQUIRED_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")


@dataclass
class MazeConfig:
    """Validated maze configuration."""

    width: int
    height: int
    entry: Tuple[int, int]
    exit: Tuple[int, int]
    output_file: str
    perfect: bool
    seed: Optional[int]


def read_config(path: str) -> Dict[str, str]:
    """Read a KEY=VALUE configuration file.


    Args:
        path: Path to the configuration file.

    Returns:
        A dictionary mapping each key to its raw string value.

    Raises:
        ConfigError: If the file cannot be read or a line is malformed.
    """
    raw: Dict[str, str] = {}
    try:
        with open(path, "r", encoding="utf-8") as file:
            for number, line in enumerate(file, start=1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                key, sep, value = line.partition("=")
                key = key.strip()
                value = value.strip()
                if not sep:
                    raise ConfigError(
                        f"line {number}: missing '=' in '{line}'"
                    )
                if not key:
                    raise ConfigError(f"line {number}: empty key")
                if key in raw:
                    raise ConfigError(
                        f"line {number}: duplicated key '{key}'"
                    )
                raw[key] = value
    except FileNotFoundError:
        raise ConfigError(f"config file not found: '{path}'")
    except PermissionError:
        raise ConfigError(f"no permission to read: '{path}'")
    except (OSError, UnicodeDecodeError) as error:
        raise ConfigError(f"cannot read '{path}': {error}")
    return raw


def _parse_int(key: str, text: str) -> int:
    """Convert text to int or raise ConfigError."""
    try:
        return int(text)
    except ValueError:
        raise ConfigError(f"{key} must be an integer, got '{text}'")


def _parse_point(key: str, text: str) -> Tuple[int, int]:
    """Convert 'x,y' to a tuple (x, y) or raise ConfigError."""
    parts = text.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key} must look like x,y, got '{text}'")
    x = _parse_int(key, parts[0].strip())
    y = _parse_int(key, parts[1].strip())
    return (x, y)


def _parse_bool(key: str, text: str) -> bool:
    """Convert 'True'/'False' to bool or raise ConfigError."""
    lowered = text.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise ConfigError(f"{key} must be True or False, got '{text}'")


def parse_config(path: str) -> MazeConfig:
    """Read, convert and validate the configuration file.

    Args:
        path: Path to the configuration file.

    Returns:
        A validated MazeConfig.

    Raises:
        ConfigError: If the file is unreadable or any value is invalid.
    """
    raw = read_config(path)

    missing = [key for key in REQUIRED_KEYS if key not in raw]
    if missing:
        raise ConfigError("missing keys: " + ", ".join(missing))

    width = _parse_int("WIDTH", raw["WIDTH"])
    height = _parse_int("HEIGHT", raw["HEIGHT"])
    if width < 1 or height < 1:
        raise ConfigError("WIDTH and HEIGHT must be at least 1")

    entry = _parse_point("ENTRY", raw["ENTRY"])
    exit_cell = _parse_point("EXIT", raw["EXIT"])
    for name, (x, y) in (("ENTRY", entry), ("EXIT", exit_cell)):
        if not (0 <= x < width and 0 <= y < height):
            raise ConfigError(
                f"{name} {x},{y} is outside the {width}x{height} maze"
            )
    if entry == exit_cell:
        raise ConfigError("ENTRY and EXIT must be different")

    output_file = raw["OUTPUT_FILE"]
    if not output_file:
        raise ConfigError("OUTPUT_FILE cannot be empty")

    perfect = _parse_bool("PERFECT", raw["PERFECT"])

    seed: Optional[int] = None
    if "SEED" in raw:
        seed = _parse_int("SEED", raw["SEED"])

    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit_cell,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
    )

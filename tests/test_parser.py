"""Tests for app.config_parser."""

from pathlib import Path

import pytest

from app.config_parser import ConfigError, parse_config, read_config

VALID = (
    "# comment\n"
    "WIDTH=20\n"
    "HEIGHT=15\n"
    "ENTRY=0,0\n"
    "EXIT=19,14\n"
    "OUTPUT_FILE=maze.txt\n"
    "PERFECT=False\n"
    "SEED=42\n"
)


def write(tmp_path: Path, text: str) -> str:
    """Write text to a temporary config file and return its path."""
    file = tmp_path / "config.txt"
    file.write_text(text, encoding="utf-8")
    return str(file)


def test_read_config_ignores_comments_and_blanks(tmp_path: Path) -> None:
    """Comments and empty lines are skipped."""
    path = write(tmp_path, "# hi\n\nWIDTH=5\n")
    assert read_config(path) == {"WIDTH": "5"}


def test_read_config_keeps_all_lines(tmp_path: Path) -> None:
    """Every KEY=VALUE pair is read (this caught the indentation bug)."""
    raw = read_config(write(tmp_path, VALID))
    assert len(raw) == 7
    assert raw["EXIT"] == "19,14"


def test_parse_valid_config(tmp_path: Path) -> None:
    """A valid file is converted to the right types."""
    config = parse_config(write(tmp_path, VALID))
    assert config.width == 20
    assert config.height == 15
    assert config.entry == (0, 0)
    assert config.exit_ == (19, 14)
    assert config.output_file == "maze.txt"
    assert config.perfect is False
    assert config.seed == 42


def test_seed_is_optional(tmp_path: Path) -> None:
    """Without SEED, the seed is None."""
    text = VALID.replace("SEED=42\n", "")
    assert parse_config(write(tmp_path, text)).seed is None


def test_file_not_found(tmp_path: Path) -> None:
    """A missing file raises ConfigError."""
    with pytest.raises(ConfigError):
        parse_config(str(tmp_path / "nope.txt"))


def test_line_without_equals(tmp_path: Path) -> None:
    """A line without '=' is rejected."""
    with pytest.raises(ConfigError, match="missing '='"):
        read_config(write(tmp_path, "WIDTH 20\n"))


def test_empty_key(tmp_path: Path) -> None:
    """A line like '=20' is rejected."""
    with pytest.raises(ConfigError, match="empty key"):
        read_config(write(tmp_path, "=20\n"))


def test_duplicated_key(tmp_path: Path) -> None:
    """A repeated key is rejected."""
    with pytest.raises(ConfigError, match="duplicated"):
        read_config(write(tmp_path, "WIDTH=1\nWIDTH=2\n"))


def test_missing_required_key(tmp_path: Path) -> None:
    """A missing mandatory key is reported."""
    text = VALID.replace("HEIGHT=15\n", "")
    with pytest.raises(ConfigError, match="HEIGHT"):
        parse_config(write(tmp_path, text))


@pytest.mark.parametrize(
    "old, new",
    [
        ("WIDTH=20", "WIDTH=abc"),
        ("WIDTH=20", "WIDTH=-3"),
        ("HEIGHT=15", "HEIGHT=0"),
        ("EXIT=19,14", "EXIT=0,0"),
        ("EXIT=19,14", "EXIT=50,50"),
        ("EXIT=19,14", "EXIT=19"),
        ("ENTRY=0,0", "ENTRY=a,b"),
        ("ENTRY=0,0", "ENTRY=-1,0"),
        ("PERFECT=False", "PERFECT=quizas"),
        ("OUTPUT_FILE=maze.txt", "OUTPUT_FILE="),
        ("SEED=42", "SEED=xyz"),
    ],
)
def test_invalid_values(tmp_path: Path, old: str, new: str) -> None:
    """Each invalid value raises ConfigError."""
    text = VALID.replace(old, new)
    with pytest.raises(ConfigError):
        parse_config(write(tmp_path, text))


def test_perfect_is_case_insensitive(tmp_path: Path) -> None:
    """'true' in any case is accepted."""
    text = VALID.replace("PERFECT=False", "PERFECT=TRUE")
    assert parse_config(write(tmp_path, text)).perfect is True

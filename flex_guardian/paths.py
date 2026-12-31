"""Consistent matching and display of repository-relative file names."""

import fnmatch
import stat
import unicodedata
from pathlib import Path

from .model import GuardianError

EXCLUDED_DIRS = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        ".venv",
        "venv",
        "node_modules",
        "__pycache__",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        ".tox",
        ".nox",
        ".gradle",
        "build",
        "dist",
        ".eggs",
        ".guardian-reports",
    }
)


def is_link(info: object) -> bool:
    # Windows junctions and other reparse points may redirect outside the tree.
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def root_path(path: Path) -> Path:
    try:
        if is_link(path.lstat()) or not path.is_dir():
            raise GuardianError("bad_root")
        return path.resolve(strict=True)
    except (OSError, RuntimeError):
        raise GuardianError("bad_root") from None


def excluded(path: str, patterns: tuple[str, ...]) -> bool:
    return any(fnmatch.fnmatchcase(path, item.rstrip("/")) for item in patterns)


def display(path: str) -> str:
    """Neutralize terminal escape codes, bidi overrides and undecodable bytes."""
    return "".join(
        f"\\u{ord(c):04x}" if unicodedata.category(c)[0] == "C" or c in "\u2028\u2029" else c
        for c in path
    )

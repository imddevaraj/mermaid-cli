"""Discover Python source files in a project tree."""

from __future__ import annotations

from pathlib import Path

DEFAULT_EXCLUDES = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
    "dist",
    "build",
}


def find_python_files(root: Path, *, exclude: tuple[str, ...] = ()) -> list[Path]:
    """Return Python files under root, skipping common cache and venv dirs."""
    skip = DEFAULT_EXCLUDES | set(exclude)
    files: list[Path] = []

    if root.is_file():
        if root.suffix == ".py":
            return [root.resolve()]
        msg = f"Not a Python file: {root}"
        raise ValueError(msg)

    for path in sorted(root.rglob("*.py")):
        if any(part in skip for part in path.parts):
            continue
        files.append(path.resolve())

    if not files:
        msg = f"No Python files found under {root}"
        raise ValueError(msg)

    return files

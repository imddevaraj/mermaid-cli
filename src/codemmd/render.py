"""Render Mermaid source to image formats via @mermaid-js/mermaid-cli."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def _mermaid_renderer_cmd() -> list[str]:
    """Return the command prefix for the npm Mermaid CLI renderer."""
    if override := os.environ.get("MERMAID_CLI"):
        return override.split()

    if shutil.which("npx"):
        return ["npx", "-y", "@mermaid-js/mermaid-cli"]

    current = Path(sys.argv[0]).resolve()
    candidate = shutil.which("mmdc")
    if candidate and Path(candidate).resolve() != current:
        return [candidate]

    msg = (
        "Mermaid renderer not found. Install Node.js and either:\n"
        "  npm install -g @mermaid-js/mermaid-cli\n"
        "  # or set MERMAID_CLI to a custom renderer command"
    )
    raise RuntimeError(msg)


def render_mermaid(
    source: Path | str,
    output: Path,
    *,
    theme: str = "default",
    background: str = "white",
) -> Path:
    """Render a .mmd file or raw Mermaid string to SVG/PNG/PDF."""
    output.parent.mkdir(parents=True, exist_ok=True)

    if isinstance(source, Path):
        input_path = source
        cleanup = False
    else:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".mmd", delete=False, encoding="utf-8")
        tmp.write(source)
        tmp.close()
        input_path = Path(tmp.name)
        cleanup = True

    try:
        cmd = [
            *_mermaid_renderer_cmd(),
            "-i",
            str(input_path),
            "-o",
            str(output),
            "-t",
            theme,
            "-b",
            background,
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as exc:
        msg = exc.stderr.strip() or exc.stdout.strip() or "Mermaid render failed"
        raise RuntimeError(msg) from exc
    finally:
        if cleanup:
            input_path.unlink(missing_ok=True)

    return output

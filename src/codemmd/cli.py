"""Command-line interface for generating Mermaid diagrams from Python code."""

from __future__ import annotations

from pathlib import Path

import click

from codemmd import __version__
from codemmd.class_diagram import generate_class_diagram
from codemmd.deps_diagram import generate_deps_diagram
from codemmd.render import render_mermaid


def _write_or_print(content: str, output: Path | None) -> None:
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(content, encoding="utf-8")
        click.echo(f"Wrote {output}")
    else:
        click.echo(content, nl=False)


@click.group()
@click.version_option(version=__version__)
def main() -> None:
    """Generate Mermaid diagrams from Python source code."""


@main.command("classes")
@click.argument("source", type=click.Path(exists=True, path_type=Path))
@click.option("-o", "--output", type=click.Path(path_type=Path), help="Write diagram to file.")
@click.option(
    "--direction",
    type=click.Choice(["TB", "BT", "LR", "RL"], case_sensitive=False),
    default="TB",
    show_default=True,
)
@click.option("--exclude", multiple=True, help="Directory name to skip while scanning.")
def classes_cmd(
    source: Path,
    output: Path | None,
    direction: str,
    exclude: tuple[str, ...],
) -> None:
    """Generate a class diagram from Python source."""
    diagram = generate_class_diagram(source, direction=direction.upper(), exclude=exclude)
    _write_or_print(diagram, output)


@main.command("deps")
@click.argument("source", type=click.Path(exists=True, path_type=Path))
@click.option("-o", "--output", type=click.Path(path_type=Path), help="Write diagram to file.")
@click.option(
    "--direction",
    type=click.Choice(["TB", "BT", "LR", "RL"], case_sensitive=False),
    default="LR",
    show_default=True,
)
@click.option("--exclude", multiple=True, help="Directory name to skip while scanning.")
def deps_cmd(source: Path, output: Path | None, direction: str, exclude: tuple[str, ...]) -> None:
    """Generate a module dependency graph from Python imports."""
    diagram = generate_deps_diagram(source, direction=direction.upper(), exclude=exclude)
    _write_or_print(diagram, output)


@main.command("render")
@click.argument("source", type=click.Path(exists=True, path_type=Path))
@click.option("-o", "--output", required=True, type=click.Path(path_type=Path))
@click.option("--theme", default="default", show_default=True)
@click.option("--background", "-b", default="white", show_default=True)
def render_cmd(source: Path, output: Path, theme: str, background: str) -> None:
    """Render a .mmd file to SVG/PNG/PDF using @mermaid-js/mermaid-cli."""
    result = render_mermaid(source, output, theme=theme, background=background)
    click.echo(f"Rendered {result}")

# codemmd

Generate [Mermaid](https://mermaid.js.org/) class and dependency diagrams from Python source code.

> **Note:** This package is published on PyPI as [`codemmd`](https://pypi.org/project/codemmd/). The name `mermaid-cli` is already taken by a different tool that renders `.mmd` files.

## Install

```bash
pip install codemmd
```

Or with [uv](https://docs.astral.sh/uv/):

```bash
uv tool install codemmd
```

Then run directly:

```bash
codemmd --help
```

## Quick start

```bash
# Class diagram from a Python package or file
codemmd classes src/ -o docs/classes.mmd

# Module import dependency graph
codemmd deps src/ -o docs/deps.mmd

# Render to SVG (requires Node.js)
codemmd render docs/classes.mmd -o docs/classes.svg
```

## Commands

| Command | Description |
|---------|-------------|
| `codemmd classes <path>` | Generate a class diagram (default direction: TB) |
| `codemmd deps <path>` | Generate a module dependency graph (default direction: LR) |
| `codemmd render <file.mmd>` | Render `.mmd` to SVG/PNG/PDF via `@mermaid-js/mermaid-cli` |

Common options:

```bash
codemmd classes src/ -o output.mmd --direction LR
codemmd deps src/ -o deps.mmd --exclude tests --exclude .venv
codemmd render output.mmd -o output.svg --theme dark -b transparent
```

The `render` command uses `npx @mermaid-js/mermaid-cli` by default. Override with the `MERMAID_CLI` environment variable.

## Development

Clone the repo and install in editable mode:

```bash
git clone https://github.com/imddevaraj/mermaid-cli.git
cd mermaid-cli
uv sync
uv tool install --editable .
```

Poe tasks (install [poethepoet](https://poethepoet.natn.io/) globally with `uv tool install poethepoet`):

| Task | Description |
|------|-------------|
| `poe demo` | Generate sample diagrams |
| `poe build` | Build wheel and sdist |
| `poe lint` | Run ruff |
| `poe format` | Format with ruff |

See [PUBLISHING.md](PUBLISHING.md) for PyPI release instructions.

## License

MIT

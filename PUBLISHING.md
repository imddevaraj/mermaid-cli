# Publishing to PyPI

This project is published as **[codemmd](https://pypi.org/project/codemmd/)** on PyPI.

The name `mermaid-cli` is already used by another package (a Mermaid file renderer). This tool generates Mermaid diagrams **from Python source code**, so it uses the distinct name `codemmd`.

## Prerequisites

1. Create a [PyPI account](https://pypi.org/account/register/)
2. Create the `codemmd` project on PyPI (first upload creates it automatically)
3. Push this repo to GitHub and update `[project.urls]` in `pyproject.toml` if your repo URL differs

## Option 1: GitHub Release (recommended)

Trusted publishing avoids storing API tokens in GitHub secrets.

### One-time setup

1. On [pypi.org](https://pypi.org/manage/account/publishing/), add a trusted publisher:
   - PyPI project name: `codemmd`
   - Owner: your GitHub username or org
   - Repository: `codemmd` (or your repo name)
   - Workflow: `publish.yml`
   - Environment: `pypi`

2. In GitHub repo settings, create an environment named `pypi` (optional but matches the workflow)

### Release

1. Bump the version in `pyproject.toml` and `src/codemmd/__init__.py`
2. Commit and push
3. Create a GitHub Release (tag e.g. `v0.1.0`)
4. The `Publish` workflow builds and uploads to PyPI

## Option 2: Manual publish with uv

### Test on TestPyPI first

```bash
# Create token at https://test.pypi.org/manage/account/token/
export UV_PUBLISH_TOKEN="pypi-..."
export UV_PUBLISH_URL="https://test.pypi.org/legacy/"

uv build
uv publish dist/*
```

Verify install:

```bash
pip install --index-url https://test.pypi.org/simple/ codemmd
codemmd --help
```

### Publish to PyPI

```bash
# Create token at https://pypi.org/manage/account/token/
export UV_PUBLISH_TOKEN="pypi-..."

uv build
uv publish dist/*
```

## Version checklist

Before each release:

- [ ] Update `version` in `pyproject.toml`
- [ ] Update `__version__` in `src/codemmd/__init__.py`
- [ ] Run `poe lint` and `poe build`
- [ ] Tag the release (`git tag v0.1.0 && git push origin v0.1.0`)

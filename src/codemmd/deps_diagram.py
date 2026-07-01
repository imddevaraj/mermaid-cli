"""Generate Mermaid module dependency graphs from Python imports."""

from __future__ import annotations

import ast
from pathlib import Path

from codemmd.discovery import find_python_files


def _module_name(path: Path, root: Path) -> str:
    rel = path.relative_to(root)
    parts = list(rel.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts) if parts else path.stem


def _import_targets(tree: ast.AST) -> set[str]:
    targets: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                targets.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                targets.add(node.module.split(".")[0])
            elif node.level and node.level > 0:
                continue

    return targets


def generate_deps_diagram(
    source: Path,
    *,
    direction: str = "LR",
    exclude: tuple[str, ...] = (),
) -> str:
    """Return Mermaid flowchart source for module import dependencies."""
    root = source.resolve()
    if not root.is_dir():
        root = root.parent
    files = find_python_files(source, exclude=exclude)
    modules = {_module_name(path, root) for path in files}
    edges: set[tuple[str, str]] = set()

    for path in files:
        module = _module_name(path, root)
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for target in _import_targets(tree):
            if target in modules and target != module:
                edges.add((module, target))

    lines = [
        "flowchart " + direction,
        "    classDef moduleNode fill:#1565C0,stroke:#0D47A1,color:#fff",
    ]

    for module in sorted(modules):
        node_id = module.replace(".", "_")
        label = module.replace('"', "'")
        lines.append(f'    {node_id}["{label}"]:::moduleNode')

    for source_mod, target_mod in sorted(edges):
        lines.append(f"    {source_mod.replace('.', '_')} --> {target_mod.replace('.', '_')}")

    if not edges:
        lines.append('    empty["No internal imports found"]')

    return "\n".join(lines) + "\n"

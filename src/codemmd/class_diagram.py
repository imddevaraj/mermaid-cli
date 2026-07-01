"""Generate Mermaid class diagrams from Python AST."""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path

from codemmd.discovery import find_python_files


@dataclass
class ClassInfo:
    name: str
    module: str
    doc: str = ""
    bases: list[str] = field(default_factory=list)
    members: list[str] = field(default_factory=list)
    is_abstract: bool = False


def _format_annotation(node: ast.expr | None) -> str:
    if node is None:
        return ""
    try:
        return ast.unparse(node)
    except Exception:
        return "Any"


def _decorator_name(decorator: ast.expr) -> str | None:
    if isinstance(decorator, ast.Name):
        return decorator.id
    if isinstance(decorator, ast.Attribute):
        return decorator.attr
    if isinstance(decorator, ast.Call):
        return _decorator_name(decorator.func)
    return None


def _method_signature(func: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    decorators = {_decorator_name(d) for d in func.decorator_list}
    prefix = "+" if not func.name.startswith("_") else "-"
    args = []
    for arg in func.args.args:
        if arg.arg == "self" or arg.arg == "cls":
            continue
        annotation = _format_annotation(arg.annotation)
        args.append(f"{arg.arg}: {annotation}" if annotation else arg.arg)

    return_type = _format_annotation(func.returns)
    signature = f"{prefix} {func.name}({', '.join(args)})"
    if return_type:
        signature += f" {return_type}"
    if "staticmethod" in decorators:
        signature += " $"
    if "classmethod" in decorators:
        signature += " $"
    if "abstractmethod" in decorators:
        signature += " *"
    return signature


def _collect_class_info(module_name: str, node: ast.ClassDef) -> ClassInfo:
    decorators = {_decorator_name(d) for d in node.decorator_list}
    bases = [_format_annotation(base) for base in node.bases]
    members: list[str] = []

    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if item.name.startswith("__") and item.name.endswith("__") and item.name != "__init__":
                continue
            if "property" in {_decorator_name(d) for d in item.decorator_list}:
                prefix = "+" if not item.name.startswith("_") else "-"
                return_type = _format_annotation(item.returns)
                members.append(f"{prefix} {item.name}: {return_type or 'Any'}")
            else:
                members.append(_method_signature(item))
        elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            prefix = "+" if not item.target.id.startswith("_") else "-"
            annotation = _format_annotation(item.annotation)
            members.append(f"{prefix} {item.target.id}: {annotation or 'Any'}")

    return ClassInfo(
        name=node.name,
        module=module_name,
        doc=ast.get_docstring(node) or "",
        bases=bases,
        members=members,
        is_abstract="abstractmethod" in decorators or "ABC" in bases,
    )


def _module_name(path: Path, root: Path) -> str:
    rel = path.relative_to(root)
    parts = list(rel.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts) if parts else path.stem


def _parse_classes(path: Path, root: Path) -> list[ClassInfo]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    module = _module_name(path, root)
    return [
        _collect_class_info(module, node) for node in tree.body if isinstance(node, ast.ClassDef)
    ]


def generate_class_diagram(
    source: Path,
    *,
    direction: str = "TB",
    exclude: tuple[str, ...] = (),
) -> str:
    """Return Mermaid classDiagram source for all classes under source."""
    root = source.resolve()
    if not root.is_dir():
        root = root.parent
    files = find_python_files(source, exclude=exclude)
    classes: list[ClassInfo] = []

    for path in files:
        classes.extend(_parse_classes(path, root))

    lines = ["classDiagram", f"    direction {direction}"]
    seen: set[str] = set()

    for info in sorted(classes, key=lambda c: (c.module, c.name)):
        class_id = f"{info.module}.{info.name}".replace(".", "_")
        if class_id in seen:
            continue
        seen.add(class_id)

        lines.append(f"    class {class_id} {{")
        if info.is_abstract:
            lines.append("        <<abstract>>")
        if info.doc:
            first_line = info.doc.strip().splitlines()[0]
            lines.append(f"        %% {first_line}")
        for member in info.members:
            lines.append(f"        {member}")
        lines.append("    }")

        for base in info.bases:
            base_id = base.replace(".", "_")
            if base_id and base_id != class_id:
                lines.append(f"    {base_id} <|-- {class_id}")

    if len(lines) == 2:
        lines.append('    note "No classes found"')

    return "\n".join(lines) + "\n"

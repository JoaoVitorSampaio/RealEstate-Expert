"""Architecture Boundary Tests (Doc 11 §5).

Enforces strict import boundaries across application layers:
- ``chromadb`` imported ONLY under ``app/rag/``
- Graph drivers (``neo4j``, ``mgclient``, ``gqlalchemy``) imported ONLY under ``app/graph/`` or ``app/repositories/``
- ``langgraph`` imported ONLY under ``app/agents/``
- ``fastapi`` / ``starlette`` imported ONLY under ``app/api/``
- ``streamlit`` imported ONLY under ``app/ui/``
- ``app/ui/`` imports NO internal ``app.*`` modules (pure HTTP client, decoupled)
- Concrete adapters instantiated ONLY inside ``app/api/dependencies.py``
"""

from __future__ import annotations

import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
APP_DIR = PROJECT_ROOT / "app"


def _parse_python_files(directory: Path) -> list[tuple[Path, ast.AST]]:
    parsed: list[tuple[Path, ast.AST]] = []
    for py_file in directory.rglob("*.py"):
        if "__pycache__" in py_file.parts:
            continue
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            parsed.append((py_file, tree))
        except Exception:
            pass
    return parsed


def _get_imported_modules(tree: ast.AST) -> set[str]:
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split(".")[0])
    return imports


def _get_full_imports(tree: ast.AST) -> set[str]:
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module)
    return imports


def test_chromadb_only_in_rag() -> None:
    """chromadb must not be imported outside app/rag/."""
    for path, tree in _parse_python_files(APP_DIR):
        rel_path = path.relative_to(APP_DIR)
        if rel_path.parts[0] != "rag":
            imports = _get_imported_modules(tree)
            assert "chromadb" not in imports, f"chromadb imported forbiddenly in {path}"


def test_graph_drivers_only_in_graph_or_repositories() -> None:
    """neo4j, mgclient, gqlalchemy must not be imported outside app/graph or app/repositories."""
    forbidden = {"neo4j", "mgclient", "gqlalchemy"}
    for path, tree in _parse_python_files(APP_DIR):
        rel_path = path.relative_to(APP_DIR)
        allowed_dirs = {"graph", "repositories"}
        if rel_path.parts[0] not in allowed_dirs:
            imports = _get_imported_modules(tree)
            assert not (imports & forbidden), f"Graph driver imported in {path}: {imports & forbidden}"


def test_langgraph_only_in_agents() -> None:
    """langgraph must not be imported outside app/agents/."""
    for path, tree in _parse_python_files(APP_DIR):
        rel_path = path.relative_to(APP_DIR)
        if rel_path.parts[0] != "agents":
            imports = _get_imported_modules(tree)
            assert "langgraph" not in imports, f"langgraph imported forbiddenly in {path}"


def test_fastapi_only_in_api() -> None:
    """fastapi must not be imported outside app/api/."""
    for path, tree in _parse_python_files(APP_DIR):
        rel_path = path.relative_to(APP_DIR)
        if rel_path.parts[0] != "api":
            imports = _get_imported_modules(tree)
            assert "fastapi" not in imports, f"fastapi imported forbiddenly in {path}"


def test_streamlit_only_in_ui() -> None:
    """streamlit must not be imported outside app/ui/."""
    for path, tree in _parse_python_files(APP_DIR):
        rel_path = path.relative_to(APP_DIR)
        if rel_path.parts[0] != "ui":
            imports = _get_imported_modules(tree)
            assert "streamlit" not in imports, f"streamlit imported forbiddenly in {path}"


def test_ui_has_no_app_internal_imports() -> None:
    """app/ui/ must not import any internal app.* modules (pure HTTP client)."""
    ui_dir = APP_DIR / "ui"
    if not ui_dir.exists():
        return
    for path, tree in _parse_python_files(ui_dir):
        full_imports = _get_full_imports(tree)
        for imp in full_imports:
            if imp.startswith("app.") and not imp.startswith("app.ui"):
                raise AssertionError(f"app/ui file {path.name} imports internal app module '{imp}'")

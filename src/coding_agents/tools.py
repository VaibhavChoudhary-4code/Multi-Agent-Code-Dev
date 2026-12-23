import re
from pathlib import Path

from .config import SOURCE_DIR, WORKSPACE_DIR

IGNORED_DIRECTORIES = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "node_modules", "dist", "build",
    "target", ".gradle", ".next", ".idea", ".tox", ".cache",
}


def _safe_path(root: Path, relative_path: str, boundary: str) -> Path:
    candidate = (root / relative_path).resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError(f"Path escapes the configured {boundary}")
    return candidate


def safe_path(relative_path: str) -> Path:
    """Resolve a path inside the disposable workspace only."""
    return _safe_path(WORKSPACE_DIR, relative_path, "workspace")


def safe_source_path(relative_path: str) -> Path:
    """Resolve a read-only source path inside the repository only."""
    return _safe_path(SOURCE_DIR, relative_path, "source directory")


def list_files() -> list[str]:
    """List files in the disposable workspace."""
    if not WORKSPACE_DIR.exists():
        return []

    return sorted(
        str(path.relative_to(WORKSPACE_DIR))
        for path in WORKSPACE_DIR.rglob("*")
        if path.is_file()
        and not any(part in IGNORED_DIRECTORIES for part in path.relative_to(WORKSPACE_DIR).parts)
    )


def list_source_files() -> list[str]:
    """List repository source files without crossing into generated environments."""
    if not SOURCE_DIR.exists():
        return []

    return sorted(
        str(path.relative_to(SOURCE_DIR))
        for path in SOURCE_DIR.rglob("*")
        if path.is_file()
        and not any(part in IGNORED_DIRECTORIES for part in path.relative_to(SOURCE_DIR).parts)
        and (WORKSPACE_DIR == SOURCE_DIR or WORKSPACE_DIR not in path.parents)
    )


def _select_relevant_files(task: str, plan: str, names: list[str], reader, limit: int) -> list[str]:
    terms = {
        word.lower()
        for word in re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", task + " " + plan)
    }
    if not terms or limit <= 0:
        return []

    scored = []
    for name in names[:500]:
        path_terms = {
            word.lower()
            for word in re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", name.replace(".", " "))
        }
        score = len(terms & path_terms) * 4
        try:
            content = reader(name)[:8000].lower()
        except (OSError, UnicodeError, ValueError):
            content = ""
        score += sum(content.count(term) for term in terms)
        if score:
            scored.append((score, name))

    scored.sort(key=lambda item: (-item[0], item[1]))
    return [name for _, name in scored[:limit]]


def select_relevant_files(task: str, plan: str, limit: int = 20) -> list[str]:
    """Rank files in the disposable workspace for coding tasks."""
    return _select_relevant_files(task, plan, list_files(), read_file, limit)


def select_relevant_source_files(task: str, plan: str, limit: int = 20) -> list[str]:
    """Rank files in the source repository for read-only analysis."""
    return _select_relevant_files(task, plan, list_source_files(), read_source_file, limit)


def read_file(relative_path: str) -> str:
    """Read a file from the disposable workspace."""
    return safe_path(relative_path).read_text(encoding="utf-8")


def read_source_file(relative_path: str) -> str:
    """Read a file from the repository source tree."""
    return safe_source_path(relative_path).read_text(encoding="utf-8")


def write_file(relative_path: str, content: str) -> None:
    path = safe_path(relative_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

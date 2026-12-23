import re
from pathlib import Path

from .config import WORKSPACE_DIR

IGNORED_DIRECTORIES = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "node_modules", "dist", "build",
    "target", ".gradle", ".next", ".idea", ".tox", ".cache",
}


def safe_path(relative_path: str) -> Path:
    candidate = (WORKSPACE_DIR / relative_path).resolve()
    if candidate != WORKSPACE_DIR and WORKSPACE_DIR not in candidate.parents:
        raise ValueError("Path escapes the configured workspace")
    return candidate


def list_files() -> list[str]:
    if not WORKSPACE_DIR.exists():
        return []

    return sorted(
        str(path.relative_to(WORKSPACE_DIR))
        for path in WORKSPACE_DIR.rglob("*")
        if path.is_file()
        and not any(part in IGNORED_DIRECTORIES for part in path.relative_to(WORKSPACE_DIR).parts)
    )


def select_relevant_files(task: str, plan: str, limit: int = 20) -> list[str]:
    """Rank files using both path names and a bounded content sample."""
    terms = {
        word.lower()
        for word in re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", task + " " + plan)
    }
    if not terms or limit <= 0:
        return []

    scored = []
    for name in list_files()[:500]:
        path_terms = {
            word.lower()
            for word in re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", name.replace(".", " "))
        }
        score = len(terms & path_terms) * 4
        try:
            content = read_file(name)[:8000].lower()
        except (OSError, UnicodeError, ValueError):
            content = ""
        score += sum(content.count(term) for term in terms)
        if score:
            scored.append((score, name))

    scored.sort(key=lambda item: (-item[0], item[1]))
    return [name for _, name in scored[:limit]]


def read_file(relative_path: str) -> str:
    return safe_path(relative_path).read_text(encoding="utf-8")


def write_file(relative_path: str, content: str) -> None:
    path = safe_path(relative_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

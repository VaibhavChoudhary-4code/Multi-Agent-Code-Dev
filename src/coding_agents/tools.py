from pathlib import Path

from .config import WORKSPACE_DIR


def safe_path(relative_path: str) -> Path:
    candidate = (WORKSPACE_DIR / relative_path).resolve()
    if candidate != WORKSPACE_DIR and WORKSPACE_DIR not in candidate.parents:
        raise ValueError("Path escapes the configured workspace")
    return candidate


def list_files() -> list[str]:
    if not WORKSPACE_DIR.exists():
        return []
    ignored = {".git", ".venv", "__pycache__", "node_modules"}
    return sorted(str(p.relative_to(WORKSPACE_DIR)) for p in WORKSPACE_DIR.rglob("*")
                  if p.is_file() and not any(part in ignored for part in p.parts))


def read_file(relative_path: str) -> str:
    return safe_path(relative_path).read_text(encoding="utf-8")


def write_file(relative_path: str, content: str) -> None:
    path = safe_path(relative_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

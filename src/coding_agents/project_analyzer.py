from __future__ import annotations

import json
from pathlib import Path

from .config import WORKSPACE_DIR
from .tools import list_files, read_file

IMPORTANT_FILES = {
    "pyproject.toml", "requirements.txt", "package.json", "pom.xml",
    "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
    "Cargo.toml", "go.mod", "AGENTS.md", "CONTRIBUTING.md", "README.md",
}
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", ".idea"}


def analyze_project() -> dict:
    files = list_files()
    languages: dict[str, int] = {}
    for name in files:
        suffix = Path(name).suffix.lower() or "[no extension]"
        languages[suffix] = languages.get(suffix, 0) + 1

    key_files = {}
    for name in files:
        if Path(name).name in IMPORTANT_FILES:
            try:
                key_files[name] = read_file(name)[:12000]
            except (OSError, UnicodeError, ValueError):
                continue

    return {
        "root": str(WORKSPACE_DIR),
        "file_count": len(files),
        "files": files[:300],
        "languages": dict(sorted(languages.items(), key=lambda item: (-item[1], item[0]))),
        "key_files": key_files,
    }


def format_project_context() -> str:
    return json.dumps(analyze_project(), indent=2, ensure_ascii=False)

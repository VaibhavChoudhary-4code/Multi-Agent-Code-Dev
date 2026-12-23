from __future__ import annotations

import difflib
import shutil
from pathlib import Path

from .config import WORKSPACE_DIR
from .tools import safe_path


class ChangeSet:
    """Tracks file contents before an agent iteration so changes can be reverted."""

    def __init__(self) -> None:
        self.before: dict[str, str | None] = {}

    def capture(self, relative_path: str) -> None:
        if relative_path in self.before:
            return
        path = safe_path(relative_path)
        self.before[relative_path] = path.read_text(encoding="utf-8") if path.is_file() else None

    def diff(self) -> str:
        parts = []
        for name, old in self.before.items():
            path = safe_path(name)
            new = path.read_text(encoding="utf-8") if path.is_file() else ""
            parts.extend(difflib.unified_diff(
                (old or "").splitlines(True), new.splitlines(True),
                fromfile=f"a/{name}", tofile=f"b/{name}",
            ))
        return "".join(parts)

    def rollback(self) -> None:
        for name, old in reversed(list(self.before.items())):
            path = safe_path(name)
            if old is None:
                if path.exists():
                    path.unlink()
                    parent = path.parent
                    while parent != WORKSPACE_DIR and parent.exists():
                        try:
                            parent.rmdir()
                        except OSError:
                            break
                        parent = parent.parent
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(old, encoding="utf-8")


def snapshot_workspace(destination: Path) -> None:
    """Copy a workspace snapshot, excluding generated and repository metadata."""
    if destination.exists():
        raise FileExistsError(destination)
    shutil.copytree(
        WORKSPACE_DIR,
        destination,
        ignore=shutil.ignore_patterns(".git", ".venv", "venv", "node_modules", "__pycache__"),
    )

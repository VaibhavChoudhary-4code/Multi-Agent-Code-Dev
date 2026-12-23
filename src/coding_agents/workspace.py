from __future__ import annotations

import difflib
import os
import shutil
import stat
import tempfile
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
        restore_files(self.before)


def format_workspace_diff(originals: dict[str, str | None]) -> str:
    """Return a unified diff for every file captured before agent changes."""
    parts = []
    for name, original in originals.items():
        path = safe_path(name)
        current = path.read_text(encoding="utf-8") if path.is_file() else None
        if original == current:
            continue
        before = (original or "").splitlines(True)
        after = (current or "").splitlines(True)
        parts.extend(difflib.unified_diff(
            before,
            after,
            fromfile=f"a/{name}" if original is not None else "/dev/null",
            tofile=f"b/{name}" if current is not None else "/dev/null",
        ))
    return "".join(parts)


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def restore_files(originals: dict[str, str | None]) -> None:
    for name, original in reversed(list(originals.items())):
        path = safe_path(name)
        if original is None:
            if path.exists():
                path.unlink()
        else:
            _atomic_write(path, original)


def apply_file_changes(changes: dict[str, str], originals: dict[str, str | None]) -> None:
    """Stage all files, replace them, and restore the prior state if a replace fails."""
    staged: dict[str, Path] = {}
    replaced: list[str] = []
    try:
        for name, content in changes.items():
            path = safe_path(name)
            mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as stream:
                staged[name] = Path(stream.name)
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            os.chmod(staged[name], mode)

        for name, temporary in staged.items():
            os.replace(temporary, safe_path(name))
            replaced.append(name)
    except Exception:
        restore_files({name: originals[name] for name in replaced})
        raise
    finally:
        for temporary in staged.values():
            if temporary.exists():
                temporary.unlink()


def snapshot_workspace(destination: Path) -> None:
    """Copy a workspace snapshot, excluding generated and repository metadata."""
    if destination.exists():
        raise FileExistsError(destination)
    shutil.copytree(
        WORKSPACE_DIR,
        destination,
        ignore=shutil.ignore_patterns(".git", ".venv", "venv", "node_modules", "__pycache__"),
    )

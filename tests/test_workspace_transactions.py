import os
from pathlib import Path

import pytest

from coding_agents import tools, workspace


def test_apply_file_changes_rolls_back_if_replace_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    first = tmp_path / "first.txt"
    first.write_text("before", encoding="utf-8")

    real_replace = os.replace
    failed = False

    def fail_second_replace(source, destination):
        nonlocal failed
        if Path(destination).name == "second.txt" and not failed:
            failed = True
            raise OSError("simulated disk error")
        return real_replace(source, destination)

    monkeypatch.setattr(workspace.os, "replace", fail_second_replace)

    with pytest.raises(OSError, match="simulated disk error"):
        workspace.apply_file_changes(
            {"first.txt": "after", "second.txt": "new"},
            {"first.txt": "before", "second.txt": None},
        )

    assert first.read_text(encoding="utf-8") == "before"
    assert not (tmp_path / "second.txt").exists()


def test_apply_file_changes_preserves_executable_mode(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    script = tmp_path / "run.sh"
    script.write_text("#!/bin/sh\necho before\n", encoding="utf-8")
    script.chmod(0o755)

    workspace.apply_file_changes(
        {"run.sh": "#!/bin/sh\necho after\n"},
        {"run.sh": "#!/bin/sh\necho before\n"},
    )

    assert script.stat().st_mode & 0o777 == 0o755

    workspace.restore_files({"run.sh": "#!/bin/sh\necho before\n"})
    assert script.stat().st_mode & 0o777 == 0o755

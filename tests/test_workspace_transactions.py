import os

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

    from pathlib import Path
    monkeypatch.setattr(workspace.os, "replace", fail_second_replace)

    with pytest.raises(OSError, match="simulated disk error"):
        workspace.apply_file_changes(
            {"first.txt": "after", "second.txt": "new"},
            {"first.txt": "before", "second.txt": None},
        )

    assert first.read_text(encoding="utf-8") == "before"
    assert not (tmp_path / "second.txt").exists()

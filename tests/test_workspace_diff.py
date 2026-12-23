from coding_agents import tools, workspace


def test_format_workspace_diff_includes_added_and_modified_files(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    (tmp_path / "existing.py").write_text("new_value = 2\n", encoding="utf-8")
    (tmp_path / "added.py").write_text("created = True\n", encoding="utf-8")

    diff = workspace.format_workspace_diff({
        "existing.py": "old_value = 1\n",
        "added.py": None,
    })

    assert "--- a/existing.py" in diff
    assert "+new_value = 2" in diff
    assert "/dev/null" in diff
    assert "+created = True" in diff


def test_format_workspace_diff_includes_deleted_file(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)

    diff = workspace.format_workspace_diff({"deleted.py": "before = True\n"})

    assert "--- a/deleted.py" in diff
    assert "+++ /dev/null" in diff
    assert "-before = True" in diff

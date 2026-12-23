from coding_agents.workspace import ChangeSet


def test_changeset_rolls_back_modified_and_new_files(tmp_path, monkeypatch):
    from coding_agents import tools
    from coding_agents import workspace

    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    monkeypatch.setattr(workspace, "WORKSPACE_DIR", tmp_path)
    existing = tmp_path / "existing.txt"
    existing.write_text("before", encoding="utf-8")

    changes = ChangeSet()
    changes.capture("existing.txt")
    changes.capture("nested/new.txt")
    existing.write_text("after", encoding="utf-8")
    new_file = tmp_path / "nested" / "new.txt"
    new_file.parent.mkdir()
    new_file.write_text("new", encoding="utf-8")

    changes.rollback()

    assert existing.read_text(encoding="utf-8") == "before"
    assert not new_file.exists()

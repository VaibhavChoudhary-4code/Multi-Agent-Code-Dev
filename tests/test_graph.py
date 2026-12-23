from coding_agents.graph import rollback_changes


def test_rollback_restores_original_and_removes_new_files(tmp_path, monkeypatch):
    from coding_agents import tools
    from coding_agents import graph

    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    monkeypatch.setattr(graph, "WORKSPACE_DIR", tmp_path)
    existing = tmp_path / "service.py"
    existing.write_text("original = True\n", encoding="utf-8")
    existing.write_text("broken = True\n", encoding="utf-8")
    new_file = tmp_path / "new_module.py"
    new_file.write_text("new = True\n", encoding="utf-8")

    result = rollback_changes({
        "original_files": {
            "service.py": "original = True\n",
            "new_module.py": None,
        }
    })

    assert existing.read_text(encoding="utf-8") == "original = True\n"
    assert not new_file.exists()
    assert result["rolled_back"] is True

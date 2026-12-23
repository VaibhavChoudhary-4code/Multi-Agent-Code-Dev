from coding_agents import tools


def test_select_relevant_files_ranks_matching_paths(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    (tmp_path / "billing").mkdir()
    (tmp_path / "billing" / "invoice_service.py").write_text("", encoding="utf-8")
    (tmp_path / "users.py").write_text("", encoding="utf-8")

    selected = tools.select_relevant_files("Fix invoice billing calculation", "Update invoice_service.py", limit=2)

    assert selected[0] == "billing/invoice_service.py"

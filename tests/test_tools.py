import pytest

from coding_agents.tools import safe_path


def test_safe_path_allows_workspace_file(tmp_path, monkeypatch):
    from coding_agents import tools

    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    assert safe_path("src/app.py") == tmp_path / "src" / "app.py"


def test_safe_path_rejects_parent_traversal(tmp_path, monkeypatch):
    from coding_agents import tools

    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    with pytest.raises(ValueError):
        safe_path("../outside.txt")


def test_safe_path_rejects_absolute_path(tmp_path, monkeypatch):
    from coding_agents import tools

    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    with pytest.raises(ValueError):
        safe_path(str(tmp_path.parent / "outside.txt"))


def test_source_file_discovery_uses_source_root_not_workspace(tmp_path, monkeypatch):
    from coding_agents import tools

    source = tmp_path / "repository"
    workspace = source / "workspace"
    source.mkdir()
    workspace.mkdir()
    (source / "README.md").write_text("# Source repository", encoding="utf-8")
    (source / "src").mkdir()
    (source / "src" / "app.py").write_text("print('source')", encoding="utf-8")
    (workspace / "generated.py").write_text("print('generated')", encoding="utf-8")

    monkeypatch.setattr(tools, "SOURCE_DIR", source)
    monkeypatch.setattr(tools, "WORKSPACE_DIR", workspace)

    assert tools.list_source_files() == ["README.md", "src/app.py"]
    assert tools.read_source_file("README.md") == "# Source repository"


def test_source_path_rejects_parent_traversal(tmp_path, monkeypatch):
    from coding_agents import tools

    monkeypatch.setattr(tools, "SOURCE_DIR", tmp_path)
    with pytest.raises(ValueError):
        tools.safe_source_path("../outside.txt")


def test_workspace_discovery_remains_confined_to_workspace(tmp_path, monkeypatch):
    from coding_agents import tools

    source = tmp_path / "repository"
    workspace = source / "workspace"
    workspace.mkdir(parents=True)
    (source / "README.md").write_text("# Source repository", encoding="utf-8")
    (workspace / "generated.py").write_text("print('generated')", encoding="utf-8")

    monkeypatch.setattr(tools, "SOURCE_DIR", source)
    monkeypatch.setattr(tools, "WORKSPACE_DIR", workspace)

    assert tools.list_files() == ["generated.py"]

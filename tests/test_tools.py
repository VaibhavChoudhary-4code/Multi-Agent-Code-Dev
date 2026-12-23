from pathlib import Path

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

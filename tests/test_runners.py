import json

from coding_agents.runners.registry import detect_test_command


def test_pyproject_alone_does_not_select_pytest(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[tool.poetry]\nname='docs-only'\n", encoding="utf-8")
    assert detect_test_command(tmp_path) == (None, "unknown")


def test_python_project_selects_pytest(tmp_path):
    (tmp_path / "app.py").write_text("print('hello')", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "python"
    assert command[-2:] == ["-m", "pytest"] or command[1:3] == ["-m", "pytest"]


def test_maven_project_selects_maven(tmp_path):
    (tmp_path / "pom.xml").write_text("<project/>", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "maven"
    assert command[-1] == "test"


def test_gradle_project_selects_gradle(tmp_path):
    (tmp_path / "build.gradle.kts").write_text("plugins {}", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "gradle"
    assert command[-1] == "test"


def test_node_project_requires_test_script(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"scripts":{"build":"vite build"}}), encoding="utf-8")
    assert detect_test_command(tmp_path) == (None, "unknown")


def test_node_project_selects_test_script(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"scripts":{"test":"vitest run"}}), encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "node"
    assert command == ["npm", "test", "--", "--run"]


def test_go_project_selects_go_test(tmp_path):
    (tmp_path / "go.mod").write_text("module example.com/app", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "go"
    assert command == ["go", "test", "./..."]

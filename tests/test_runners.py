import json

from coding_agents.runners.registry import detect_test_command


def test_pyproject_alone_does_not_select_pytest(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[tool.poetry]\nname='docs-only'\n", encoding="utf-8")
    assert detect_test_command(tmp_path) == (None, "unknown")


def test_python_project_selects_pytest(tmp_path):
    (tmp_path / "app.py").write_text("print('hello')", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "python"
    assert command[1:3] == ["-m", "pytest"]


def test_python_project_detects_top_level_test_package(tmp_path):
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_app.py").write_text("def test_ok(): pass", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "python"
    assert command[-1] == "-q"


def test_maven_project_selects_maven(tmp_path):
    (tmp_path / "pom.xml").write_text("<project/>", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "maven"
    assert command == ["mvn", "-B", "test"]


def test_maven_wrapper_uses_posix_shell(tmp_path):
    (tmp_path / "mvnw").write_text("#!/bin/sh\n", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path, platform="linux")
    assert ecosystem == "maven"
    assert command == ["/bin/sh", str(tmp_path / "mvnw"), "-B", "test"]


def test_maven_wrapper_uses_cmd_on_windows(tmp_path):
    (tmp_path / "mvnw.cmd").write_text("@echo off\n", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path, platform="win32")
    assert ecosystem == "maven"
    assert command == ["cmd.exe", "/d", "/c", str(tmp_path / "mvnw.cmd"), "-B", "test"]


def test_gradle_project_selects_gradle(tmp_path):
    (tmp_path / "build.gradle.kts").write_text("plugins {}", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "gradle"
    assert command == ["gradle", "test"]


def test_node_project_requires_test_script(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {"build": "vite build"}}), encoding="utf-8")
    assert detect_test_command(tmp_path) == (None, "node")


def test_node_project_selects_yarn_from_lockfile(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {"test": "vitest run"}}), encoding="utf-8")
    (tmp_path / "yarn.lock").write_text("", encoding="utf-8")
    assert detect_test_command(tmp_path) == (["yarn", "test"], "node")


def test_node_project_selects_pnpm_from_lockfile(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {"test": "vitest run"}}), encoding="utf-8")
    (tmp_path / "pnpm-lock.yaml").write_text("", encoding="utf-8")
    assert detect_test_command(tmp_path) == (["pnpm", "test"], "node")


def test_node_package_manager_field_is_respected(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"packageManager": "pnpm@9.0.0", "scripts": {"test": "vitest run"}}), encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert (command, ecosystem) == (["pnpm", "test"], "node")


def test_declared_package_manager_conflicting_with_lockfile_is_rejected(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"packageManager": "pnpm@9.0.0", "scripts": {"test": "vitest run"}}), encoding="utf-8")
    (tmp_path / "yarn.lock").write_text("", encoding="utf-8")
    assert detect_test_command(tmp_path) == (None, "node")


def test_multiple_lockfiles_are_rejected(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {"test": "vitest run"}}), encoding="utf-8")
    (tmp_path / "pnpm-lock.yaml").write_text("", encoding="utf-8")
    (tmp_path / "yarn.lock").write_text("", encoding="utf-8")
    assert detect_test_command(tmp_path) == (None, "node")


def test_unknown_declared_package_manager_is_rejected(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"packageManager": "bun@1.0.0", "scripts": {"test": "bun test"}}), encoding="utf-8")
    assert detect_test_command(tmp_path) == (None, "node")


def test_go_project_selects_go_test(tmp_path):
    (tmp_path / "go.mod").write_text("module example.com/app", encoding="utf-8")
    command, ecosystem = detect_test_command(tmp_path)
    assert ecosystem == "go"
    assert command == ["go", "test", "./..."]


def test_node_project_rejects_non_string_package_manager(tmp_path):
    (tmp_path / "package.json").write_text(
        json.dumps({"packageManager": ["pnpm"], "scripts": {"test": "vitest run"}}),
        encoding="utf-8",
    )
    assert detect_test_command(tmp_path) == (None, "node")


def test_node_project_rejects_non_string_test_script(tmp_path):
    (tmp_path / "package.json").write_text(
        json.dumps({"packageManager": "npm@10.0.0", "scripts": {"test": True}}),
        encoding="utf-8",
    )
    assert detect_test_command(tmp_path) == (None, "node")

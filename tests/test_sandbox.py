from pathlib import Path

from coding_agents.runners.sandbox import build_docker_command


def test_docker_command_applies_isolation_controls(tmp_path):
    command = build_docker_command(["python", "-m", "pytest"], tmp_path, "python")

    assert command[:3] == ["docker", "run", "--rm"]
    assert "--network" in command and "none" in command
    assert "--cap-drop" in command and "ALL" in command
    assert "--security-opt" in command and "no-new-privileges:true" in command
    assert "--pids-limit" in command
    assert "--memory" in command
    assert "--cpus" in command
    image_index = command.index("python:3.11-slim")
    assert command[image_index + 1:image_index + 3] == ["sh", "-lc"]
    assert "SANDBOX_PREREQUISITE_MISSING" in command[image_index + 3]
    assert "python -m pytest -q" in command[image_index + 3]


def test_node_sandbox_checks_package_manager_availability(tmp_path):
    command = build_docker_command(["pnpm", "test"], tmp_path, "node")
    image_index = command.index("node:22-slim")

    assert command[image_index + 1:image_index + 3] == ["sh", "-lc"]
    assert "command -v pnpm" in command[image_index + 3]
    assert "SANDBOX_PREREQUISITE_MISSING" in command[image_index + 3]

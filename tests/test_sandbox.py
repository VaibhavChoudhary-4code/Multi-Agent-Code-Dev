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
    assert command[-3:] == ["python:3.11-slim", "python", "-m"] or "python:3.11-slim" in command

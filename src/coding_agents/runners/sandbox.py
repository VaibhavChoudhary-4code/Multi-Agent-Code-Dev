from __future__ import annotations

import os
from pathlib import Path

from .config import SANDBOX_IMAGES


def build_docker_command(command: list[str], root: Path, ecosystem: str) -> list[str]:
    """Build a restricted Docker invocation for a project test command."""
    workspace = root.resolve()
    image = SANDBOX_IMAGES[ecosystem]
    docker_command = [
        "docker", "run", "--rm",
        "--network", "none",
        "--read-only",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=512m",
        "--mount", f"type=bind,src={workspace},dst=/workspace,readonly",
        "--workdir", "/workspace",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges:true",
        "--pids-limit", "128",
        "--memory", "2g",
        "--cpus", "2",
        "--env", "HOME=/tmp",
    ]
    if hasattr(os, "getuid") and hasattr(os, "getgid"):
        docker_command.extend(["--user", f"{os.getuid()}:{os.getgid()}"])

    if ecosystem == "python":
        inner = ["python", "-m", "pytest", "-q"]
    elif ecosystem == "maven":
        wrapper = workspace / "mvnw"
        inner = ["/bin/sh", "/workspace/mvnw", "-B", "test"] if wrapper.is_file() else ["mvn", "-B", "test"]
    elif ecosystem == "gradle":
        wrapper = workspace / "gradlew"
        inner = ["/bin/sh", "/workspace/gradlew", "test"] if wrapper.is_file() else ["gradle", "test"]
    else:
        inner = command

    return [*docker_command, image, *inner]

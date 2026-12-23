from __future__ import annotations

import os
import shlex
from pathlib import Path

from ..config import SANDBOX_IMAGES


def build_docker_command(command: list[str], root: Path, ecosystem: str) -> list[str]:
    """Build a restricted Docker invocation with clear runtime prerequisite checks."""
    workspace = root.resolve()
    image = SANDBOX_IMAGES[ecosystem]
    docker_command = [
        "docker", "run", "--rm",
        "--network", "none",
        "--read-only",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=512m",
        "--mount", f"type=bind,src={workspace},dst=/workspace",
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
        script = (
            "python -c 'import pytest' >/dev/null 2>&1 || "
            "{ echo 'SANDBOX_PREREQUISITE_MISSING: pytest is not installed in the configured image' >&2; exit 127; }; "
            "exec python -m pytest -q"
        )
        inner = ["sh", "-lc", script]
    elif ecosystem == "maven":
        wrapper = workspace / "mvnw"
        inner = ["/bin/sh", "/workspace/mvnw", "-B", "test"] if wrapper.is_file() else ["mvn", "-B", "test"]
    elif ecosystem == "gradle":
        wrapper = workspace / "gradlew"
        inner = ["/bin/sh", "/workspace/gradlew", "test"] if wrapper.is_file() else ["gradle", "test"]
    elif ecosystem == "node":
        package_manager = command[0]
        script = (
            f"command -v {shlex.quote(package_manager)} >/dev/null 2>&1 || "
            f"{{ echo 'SANDBOX_PREREQUISITE_MISSING: {package_manager} is not installed in the configured image' >&2; exit 127; }}; "
            f"exec {shlex.join(command)}"
        )
        inner = ["sh", "-lc", script]
    else:
        inner = command

    return [*docker_command, image, *inner]

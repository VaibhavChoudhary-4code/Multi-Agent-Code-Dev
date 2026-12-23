from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ..config import COMMAND_TIMEOUT_SECONDS, TEST_SANDBOX_ENABLED
from .sandbox import build_docker_command


def execute_test_command(command: list[str], root: Path, ecosystem: str = "python") -> dict:
    execution_command = command
    if TEST_SANDBOX_ENABLED:
        if shutil.which("docker") is None:
            return {
                "status": "unavailable", "command": command, "return_code": None, "output": "",
                "reason": "Docker is required because isolated test execution is enabled.",
            }
        if ecosystem not in {"python", "maven", "gradle", "node", "go"}:
            return {
                "status": "unavailable", "command": command, "return_code": None, "output": "",
                "reason": f"No sandbox image is configured for ecosystem: {ecosystem}",
            }
        execution_command = build_docker_command(command, root, ecosystem)
    else:
        executable = command[0]
        if ("/" not in executable and "\\" not in executable) and shutil.which(executable) is None:
            return {
                "status": "unavailable", "command": command, "return_code": None, "output": "",
                "reason": f"Required executable not found: {executable}",
            }

    try:
        result = subprocess.run(
            execution_command,
            cwd=root,
            capture_output=True,
            text=True,
            timeout=COMMAND_TIMEOUT_SECONDS,
            check=False,
            shell=False,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return {
            "status": "timeout", "command": execution_command, "return_code": None,
            "output": (stdout + "\n" + stderr)[-20000:],
            "reason": "Test command exceeded the configured timeout.",
        }
    except OSError as exc:
        return {
            "status": "unavailable", "command": execution_command, "return_code": None,
            "output": "", "reason": str(exc),
        }

    output = (result.stdout + "\n" + result.stderr).strip()
    missing_prerequisite = result.returncode == 127 and "SANDBOX_PREREQUISITE_MISSING:" in output
    return {
        "status": "unavailable" if missing_prerequisite else ("passed" if result.returncode == 0 else "failed"),
        "command": execution_command,
        "return_code": result.returncode,
        "output": output[-20000:],
        "reason": "The configured sandbox image is missing a required test runner; configure an image with the prerequisite installed." if missing_prerequisite else "",
    }

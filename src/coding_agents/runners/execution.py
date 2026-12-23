from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ..config import COMMAND_TIMEOUT_SECONDS


def execute_test_command(command: list[str], root: Path) -> dict:
    executable = command[0]
    if ("/" not in executable and "\\" not in executable) and shutil.which(executable) is None:
        return {"status":"unavailable", "command":command, "return_code":None, "output":"", "reason":f"Required executable not found: {executable}"}
    if executable.startswith("./") or executable.startswith(".\\"):
        wrapper = (root / executable).resolve()
        if root.resolve() not in wrapper.parents or not wrapper.is_file():
            return {"status":"unavailable", "command":command, "return_code":None, "output":"", "reason":"Project test wrapper is missing or outside the workspace."}
        if wrapper.stat().st_mode & 0o111 == 0:
            return {"status":"unavailable", "command":command, "return_code":None, "output":"", "reason":"Project test wrapper is not executable."}
    try:
        result = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=COMMAND_TIMEOUT_SECONDS, check=False, shell=False)
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return {"status":"timeout", "command":command, "return_code":None, "output":(stdout + "\n" + stderr)[-20000:], "reason":"Test command exceeded the configured timeout."}
    except OSError as exc:
        return {"status":"unavailable", "command":command, "return_code":None, "output":"", "reason":str(exc)}
    output = (result.stdout + "\n" + result.stderr).strip()
    return {"status":"passed" if result.returncode == 0 else "failed", "command":command, "return_code":result.returncode, "output":output[-20000:], "reason":""}

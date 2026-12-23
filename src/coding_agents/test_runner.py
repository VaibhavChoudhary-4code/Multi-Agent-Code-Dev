from __future__ import annotations

import subprocess
import sys
from dataclasses import asdict, dataclass

from .config import COMMAND_TIMEOUT_SECONDS, WORKSPACE_DIR


@dataclass
class TestResult:
    status: str
    command: list[str]
    return_code: int | None
    output: str
    reason: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def run_project_tests() -> dict:
    """Run a conservative default test command; never invoke a shell."""
    if (WORKSPACE_DIR / "pyproject.toml").exists():
        command = [sys.executable, "-m", "pytest", "-q"]
    elif (WORKSPACE_DIR / "pytest.ini").exists() or (WORKSPACE_DIR / "tests").is_dir():
        command = [sys.executable, "-m", "pytest", "-q"]
    else:
        return TestResult(
            status="not_configured",
            command=[],
            return_code=None,
            output="",
            reason="No supported Python test configuration was detected. Configure a project-specific test runner before execution.",
        ).to_dict()

    try:
        completed = subprocess.run(
            command,
            cwd=WORKSPACE_DIR,
            capture_output=True,
            text=True,
            timeout=COMMAND_TIMEOUT_SECONDS,
            check=False,
            shell=False,
        )
    except FileNotFoundError as exc:
        return TestResult("unavailable", command, None, "", str(exc)).to_dict()
    except subprocess.TimeoutExpired as exc:
        output = (exc.stdout or "") + (exc.stderr or "")
        return TestResult("timeout", command, None, str(output), "Test command exceeded the configured timeout.").to_dict()

    output = (completed.stdout + "\n" + completed.stderr).strip()
    return TestResult(
        status="passed" if completed.returncode == 0 else "failed",
        command=command,
        return_code=completed.returncode,
        output=output[-20000:],
    ).to_dict()

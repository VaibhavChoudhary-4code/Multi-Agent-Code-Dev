from .config import WORKSPACE_DIR
from .runners.execution import execute_test_command
from .runners.registry import detect_test_command


def run_project_tests() -> dict:
    command, ecosystem = detect_test_command(WORKSPACE_DIR)
    if command is None:
        return {
            "status": "not_configured",
            "command": [],
            "return_code": None,
            "output": "",
            "reason": "No supported test configuration was detected. Supported ecosystems: Python, Maven, Gradle, Node and Go.",
            "ecosystem": ecosystem,
        }

    result = execute_test_command(command, WORKSPACE_DIR, ecosystem)
    result["ecosystem"] = ecosystem
    return result

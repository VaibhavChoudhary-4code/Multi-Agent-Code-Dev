from __future__ import annotations

import json
import sys
from pathlib import Path


def detect_test_command(root: Path, platform: str | None = None) -> tuple[list[str] | None, str]:
    """Return a test command only when project metadata identifies one unambiguously."""
    platform = platform or sys.platform

    def wrapper_command(wrapper: Path, arguments: list[str]) -> list[str]:
        if platform == "win32":
            return ["cmd.exe", "/d", "/c", str(wrapper), *arguments]
        return ["/bin/sh", str(wrapper), *arguments]

    maven_wrapper = root / ("mvnw.cmd" if platform == "win32" else "mvnw")
    if maven_wrapper.is_file():
        return wrapper_command(maven_wrapper, ["-B", "test"]), "maven"
    if (root / "pom.xml").is_file():
        return ["mvn", "-B", "test"], "maven"

    gradle_wrapper = root / ("gradlew.bat" if platform == "win32" else "gradlew")
    if gradle_wrapper.is_file():
        return wrapper_command(gradle_wrapper, ["test"]), "gradle"
    if any((root / name).is_file() for name in ("build.gradle", "build.gradle.kts")):
        return ["gradle", "test"], "gradle"

    package_json = root / "package.json"
    if package_json.is_file():
        try:
            package = json.loads(package_json.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            return None, "node"
        if not isinstance(package, dict):
            return None, "node"
        scripts = package.get("scripts", {})
        if not isinstance(scripts, dict) or not isinstance(scripts.get("test"), str) or not scripts["test"].strip():
            return None, "node"

        declared = package.get("packageManager")
        if declared is not None and not isinstance(declared, str):
            return None, "node"
        lockfiles = {
            "npm": any((root / name).is_file() for name in ("package-lock.json", "npm-shrinkwrap.json")),
            "yarn": (root / "yarn.lock").is_file(),
            "pnpm": (root / "pnpm-lock.yaml").is_file(),
        }
        present = [manager for manager, exists in lockfiles.items() if exists]
        if declared:
            manager = declared.split("@", 1)[0]
            if manager not in lockfiles:
                return None, "node"
            if present and (len(present) != 1 or present[0] != manager):
                return None, "node"
        elif len(present) == 1:
            manager = present[0]
        else:
            return None, "node"

        return [manager, "test"], "node"

    if (root / "go.mod").is_file():
        return ["go", "test", "./..."], "go"

    python_project = any((root / name).is_file() for name in ("pytest.ini", "tox.ini", "requirements.txt"))
    python_project = python_project or any(root.glob("*.py"))
    tests_dir = root / "tests"
    python_project = python_project or (tests_dir.is_dir() and any(tests_dir.glob("*.py")))
    if python_project:
        return [sys.executable, "-m", "pytest", "-q"], "python"

    return None, "unknown"

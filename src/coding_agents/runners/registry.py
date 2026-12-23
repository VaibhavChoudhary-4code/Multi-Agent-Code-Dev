from __future__ import annotations

import json
import sys
from pathlib import Path


def detect_test_command(root: Path) -> tuple[list[str] | None, str]:
    """Return a conservative test command and ecosystem for a project."""
    if (root / "mvnw").is_file() or (root / "mvnw.cmd").is_file() or (root / "pom.xml").is_file():
        wrapper = root / ("mvnw.cmd" if sys.platform == "win32" else "mvnw")
        executable = str(wrapper) if wrapper.is_file() else "mvn"
        return [executable, "-B", "test"], "maven"

    gradle_wrapper = root / ("gradlew.bat" if sys.platform == "win32" else "gradlew")
    if gradle_wrapper.is_file() or any((root / name).is_file() for name in ("build.gradle", "build.gradle.kts")):
        executable = str(gradle_wrapper) if gradle_wrapper.is_file() else "gradle"
        return [executable, "test"], "gradle"

    package_json = root / "package.json"
    if package_json.is_file():
        try:
            package = json.loads(package_json.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            return None, "node"
        if isinstance(package, dict) and isinstance(package.get("scripts"), dict) and package["scripts"].get("test"):
            lockfiles = ("package-lock.json", "npm-shrinkwrap.json")
            if any((root / name).is_file() for name in lockfiles):
                return ["npm", "test", "--", "--run"], "node"
            if (root / "yarn.lock").is_file():
                return ["yarn", "test"], "node"
            if (root / "pnpm-lock.yaml").is_file():
                return ["pnpm", "test"], "node"
            return ["npm", "test", "--", "--run"], "node"

    if (root / "go.mod").is_file():
        return ["go", "test", "./..."], "go"

    python_project = any((root / name).is_file() for name in ("pytest.ini", "tox.ini", "requirements.txt"))
    python_project = python_project or any(root.glob("*.py")) or any(root.glob("**/*.py"))
    if python_project:
        return [sys.executable, "-m", "pytest", "-q"], "python"

    return None, "unknown"

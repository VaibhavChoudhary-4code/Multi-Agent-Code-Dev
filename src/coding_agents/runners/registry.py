from __future__ import annotations

import json
import sys
from pathlib import Path


def detect_test_command(root: Path, platform: str | None = None) -> tuple[list[str] | None, str]:
    """Return a project-specific test command without guessing package managers."""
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
        scripts = package.get("scripts", {}) if isinstance(package, dict) else {}
        if not isinstance(scripts, dict) or not scripts.get("test"):
            return None, "node"
        package_manager = package.get("packageManager", "") if isinstance(package, dict) else ""
        if package_manager.startswith("pnpm@") or (root / "pnpm-lock.yaml").is_file():
            return ["pnpm", "test"], "node"
        if package_manager.startswith("yarn@") or (root / "yarn.lock").is_file():
            return ["yarn", "test"], "node"
        if package_manager.startswith("npm@") or any((root / name).is_file() for name in ("package-lock.json", "npm-shrinkwrap.json")):
            return ["npm", "test"], "node"
        return None, "node"

    if (root / "go.mod").is_file():
        return ["go", "test", "./..."], "go"

    python_project = any((root / name).is_file() for name in ("pytest.ini", "tox.ini", "requirements.txt"))
    python_project = python_project or any(root.glob("*.py")) or any(root.glob("**/*.py"))
    if python_project:
        return [sys.executable, "-m", "pytest", "-q"], "python"

    return None, "unknown"

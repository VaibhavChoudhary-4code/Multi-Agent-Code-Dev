from coding_agents.runners import execution


def test_execute_test_command_returns_passed_result(tmp_path, monkeypatch):
    class Result:
        returncode = 0
        stdout = "2 passed"
        stderr = ""

    monkeypatch.setattr(execution, "TEST_SANDBOX_ENABLED", False)
    monkeypatch.setattr(execution.shutil, "which", lambda name: "/usr/bin/pytest")
    monkeypatch.setattr(execution.subprocess, "run", lambda *args, **kwargs: Result())

    result = execution.execute_test_command(["pytest", "-q"], tmp_path)

    assert result["status"] == "passed"
    assert result["return_code"] == 0


def test_execute_test_command_reports_missing_executable(tmp_path, monkeypatch):
    monkeypatch.setattr(execution, "TEST_SANDBOX_ENABLED", False)
    monkeypatch.setattr(execution.shutil, "which", lambda name: None)

    result = execution.execute_test_command(["missing-test-tool"], tmp_path)

    assert result["status"] == "unavailable"
    assert "not found" in result["reason"]


def test_sandbox_missing_prerequisite_is_unavailable(tmp_path, monkeypatch):
    class Result:
        returncode = 127
        stdout = ""
        stderr = "SANDBOX_PREREQUISITE_MISSING: pytest is not installed"

    monkeypatch.setattr(execution, "TEST_SANDBOX_ENABLED", True)
    monkeypatch.setattr(execution.shutil, "which", lambda name: "/usr/bin/docker")
    monkeypatch.setattr(execution, "build_docker_command", lambda command, root, ecosystem: ["docker", "run"])
    monkeypatch.setattr(execution.subprocess, "run", lambda *args, **kwargs: Result())

    result = execution.execute_test_command(["python", "-m", "pytest"], tmp_path, "python")

    assert result["status"] == "unavailable"
    assert "missing a required test runner" in result["reason"]

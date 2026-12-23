from coding_agents.graph import (
    is_analysis_only_task,
    rollback_changes,
    route_after_project_analysis,
)


def test_explicit_read_only_analysis_routes_to_analysis():
    task = "Perform a read-only project analysis."

    assert is_analysis_only_task(task)
    assert route_after_project_analysis({"task": task}) == "analysis"


def test_coding_task_with_source_safety_constraint_routes_to_planner():
    task = (
        "Implement the configurable file limit. "
        "Do not modify files in the source repository; write changes only to the workspace."
    )

    assert not is_analysis_only_task(task)
    assert route_after_project_analysis({"task": task}) == "planner"


def test_coding_task_with_unrelated_change_restriction_routes_to_planner():
    task = "Implement the feature and add tests. Do not modify unrelated functionality."

    assert not is_analysis_only_task(task)
    assert route_after_project_analysis({"task": task}) == "planner"


def test_only_analyze_instruction_routes_to_analysis():
    task = "Only analyze the repository; do not make changes."

    assert is_analysis_only_task(task)
    assert route_after_project_analysis({"task": task}) == "analysis"


def test_rollback_restores_original_and_removes_new_files(tmp_path, monkeypatch):
    from coding_agents import tools

    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    existing = tmp_path / "service.py"
    existing.write_text("broken = True\n", encoding="utf-8")
    new_file = tmp_path / "new_module.py"
    new_file.write_text("new = True\n", encoding="utf-8")

    result = rollback_changes(
        {
            "original_files": {
                "service.py": "original = True\n",
                "new_module.py": None,
            }
        }
    )

    assert existing.read_text(encoding="utf-8") == "original = True\n"
    assert not new_file.exists()
    assert result["rolled_back"] is True

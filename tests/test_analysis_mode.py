from coding_agents import agents
from coding_agents.graph import is_analysis_only_task, route_after_project_analysis


def test_explicit_read_only_request_uses_analysis_route():
    task = (
        "Review the existing project structure and analyse the codebase. "
        "Do not modify any files. Only analyse the repository and provide a report."
    )

    assert is_analysis_only_task(task)
    assert route_after_project_analysis({"task": task}) == "analysis"


def test_coding_request_keeps_developer_workflow():
    task = "Add input validation to the user registration endpoint and update tests."

    assert not is_analysis_only_task(task)
    assert route_after_project_analysis({"task": task}) == "planner"


def test_analysis_agent_returns_report(monkeypatch):
    monkeypatch.setattr(agents, "select_relevant_files", lambda task, plan: ["README.md"])
    monkeypatch.setattr(agents, "read_file", lambda name: "# Project documentation")
    monkeypatch.setattr(agents, "ask", lambda system, prompt: "Structured read-only report")

    result = agents.analysis_agent({
        "task": "Analyse the repository. Do not modify any files.",
        "project_context": '{"file_count": 1}',
    })

    assert result == {"analysis_report": "Structured read-only report"}

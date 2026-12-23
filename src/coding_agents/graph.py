import re

from langgraph.graph import END, START, StateGraph

from .agents import (
    analysis_agent,
    developer,
    planner,
    project_analyzer,
    reviewer,
)
from .config import MAX_REVIEW_ITERATIONS
from .state import CodingState
from .test_runner import run_project_tests
from .workspace import restore_files


_READ_ONLY_PATTERNS = (
    r"\bdo not\s+(?:modify|change|edit|write|create|delete)\b",
    r"\bdon't\s+(?:modify|change|edit|write|create|delete)\b",
    r"\b(?:analysis|read.only)[ -]only\b",
    r"\bonly\s+(?:analyse|analyze|review|inspect)\b",
)


def is_analysis_only_task(task: str) -> bool:
    normalized = " ".join(task.lower().split())
    return any(re.search(pattern, normalized) for pattern in _READ_ONLY_PATTERNS)


def route_after_project_analysis(state: CodingState) -> str:
    return "analysis" if is_analysis_only_task(state.get("task", "")) else "planner"


def test_runner(state: CodingState) -> dict:
    return {"test_result": run_project_tests()}


def rollback_changes(state: CodingState) -> dict:
    restore_files(state.get("original_files", {}))
    return {"rolled_back": True}


def route(state: CodingState) -> str:
    if state.get("approved"):
        return END
    if state.get("iteration", 0) >= MAX_REVIEW_ITERATIONS:
        return "rollback"
    return "developer"


def build_graph():
    graph = StateGraph(CodingState)
    graph.add_node("project_analyzer", project_analyzer)
    graph.add_node("analysis", analysis_agent)
    graph.add_node("planner", planner)
    graph.add_node("developer", developer)
    graph.add_node("test_runner", test_runner)
    graph.add_node("reviewer", reviewer)
    graph.add_node("rollback", rollback_changes)
    graph.add_edge(START, "project_analyzer")
    graph.add_conditional_edges("project_analyzer", route_after_project_analysis)
    graph.add_edge("analysis", END)
    graph.add_edge("planner", "developer")
    graph.add_edge("developer", "test_runner")
    graph.add_edge("test_runner", "reviewer")
    graph.add_conditional_edges("reviewer", route)
    graph.add_edge("rollback", END)
    return graph.compile()

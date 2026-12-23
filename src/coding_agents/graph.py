from langgraph.graph import END, START, StateGraph

from .agents import developer, planner, project_analyzer, reviewer
from .config import MAX_REVIEW_ITERATIONS, WORKSPACE_DIR
from .state import CodingState
from .test_runner import run_project_tests
from .tools import safe_path


def test_runner(state: CodingState) -> dict:
    return {"test_result": run_project_tests()}


def rollback_changes(state: CodingState) -> dict:
    for name, original in reversed(list(state.get("original_files", {}).items())):
        path = safe_path(name)
        if original is None:
            if path.is_file():
                path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(original, encoding="utf-8")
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
    graph.add_node("planner", planner)
    graph.add_node("developer", developer)
    graph.add_node("test_runner", test_runner)
    graph.add_node("reviewer", reviewer)
    graph.add_node("rollback", rollback_changes)
    graph.add_edge(START, "project_analyzer")
    graph.add_edge("project_analyzer", "planner")
    graph.add_edge("planner", "developer")
    graph.add_edge("developer", "test_runner")
    graph.add_edge("test_runner", "reviewer")
    graph.add_conditional_edges("reviewer", route)
    graph.add_edge("rollback", END)
    return graph.compile()

from langgraph.graph import END, START, StateGraph

from .agents import developer, planner, reviewer
from .config import MAX_REVIEW_ITERATIONS
from .state import CodingState


def route(state: CodingState) -> str:
    if state.get("approved") or state.get("iteration", 0) >= MAX_REVIEW_ITERATIONS:
        return END
    return "developer"


def build_graph():
    graph = StateGraph(CodingState)
    graph.add_node("planner", planner)
    graph.add_node("developer", developer)
    graph.add_node("reviewer", reviewer)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "developer")
    graph.add_edge("developer", "reviewer")
    graph.add_conditional_edges("reviewer", route)
    return graph.compile()

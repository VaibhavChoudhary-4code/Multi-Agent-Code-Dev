from typing import TypedDict


class CodingState(TypedDict, total=False):
    task: str
    project_context: str
    plan: str
    review_feedback: str
    test_result: dict
    approved: bool
    iteration: int
    changed_files: list[str]
    final_summary: str

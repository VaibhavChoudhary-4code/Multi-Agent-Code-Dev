from typing import TypedDict


class CodingState(TypedDict, total=False):
    task: str
    project_context: str
    analysis_report: str
    plan: str
    review_feedback: str
    test_result: dict
    approved: bool
    iteration: int
    changed_files: list[str]
    original_files: dict[str, str | None]
    rolled_back: bool
    final_summary: str

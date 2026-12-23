from typing import TypedDict


class CodingState(TypedDict, total=False):
    task: str
    plan: str
    review_feedback: str
    approved: bool
    iteration: int
    changed_files: list[str]

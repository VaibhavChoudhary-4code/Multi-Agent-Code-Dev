from pathlib import PurePosixPath

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from .config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_NUM_CTX
from .project_analyzer import format_project_context
from .state import CodingState
from .tools import (
    read_file,
    read_source_file,
    safe_path,
    select_relevant_files,
    select_relevant_source_files,
)
from .workspace import apply_file_changes

llm = ChatOllama(
    model=OLLAMA_MODEL,
    base_url=OLLAMA_BASE_URL,
    temperature=0,
    num_ctx=OLLAMA_NUM_CTX,
)

DEFAULT_GUIDELINES = """
Write clear, idiomatic, maintainable code that fits the existing project.
Prefer the simplest correct solution. Avoid unnecessary abstractions and boilerplate.
Use meaningful names and straightforward control flow.
Keep comments sparse: explain non-obvious reasons or constraints, not obvious statements.
Do not add decorative comments, repetitive docstrings, emojis, or AI-sounding filler.
Do not reformat unrelated code. Add or update tests for changed behavior.
Never claim tests passed unless they were actually run.
"""


def ask(system: str, prompt: str) -> str:
    response = llm.invoke([SystemMessage(content=system), HumanMessage(content=prompt)])
    return str(response.content)


def project_guidelines() -> str:
    try:
        return read_file("AGENTS.md")
    except (OSError, UnicodeError, ValueError):
        return DEFAULT_GUIDELINES


def project_analyzer(state: CodingState) -> dict:
    return {"project_context": format_project_context()}


def analysis_agent(state: CodingState) -> dict:
    selected_files = select_relevant_source_files(state["task"], "read-only repository analysis")
    snapshots = []
    for name in selected_files:
        try:
            snapshots.append("--- " + name + " ---\n" + read_source_file(name)[:6000])
        except (OSError, UnicodeError, ValueError):
            continue

    report = ask(
        "You are a senior software architect performing a READ-ONLY repository analysis. "
        "Do not propose or emit file changes as if they were applied. Base findings on the "
        "provided repository inventory and file contents. Clearly distinguish verified facts, "
        "risks, and recommendations. If evidence is missing, say so.",
        "Analysis request:\n"
        + state["task"]
        + "\nRepository inventory and manifests:\n"
        + state.get("project_context", "")
        + "\nRelevant source files:\n"
        + "\n".join(snapshots)
        + "\nProduce a structured report covering architecture/modules, agent interaction, "
        + "workflow execution, file safety and rollback, test discovery/execution, bugs/security "
        + "risks, and prioritized improvements where supported by the evidence.",
    )
    return {"analysis_report": report}


def planner(state: CodingState) -> dict:
    plan = ask(
        "You are a senior software architect. Create a concise ordered plan based on the "
        "actual project structure and conventions. Identify files and tests. Do not write code.",
        "Task:\n" + state["task"] + "\nProject analysis:\n" + state.get("project_context", ""),
    )
    return {"plan": plan, "iteration": 0, "approved": False, "review_feedback": ""}


def _parse_file_changes(output: str) -> dict[str, str]:
    changes = {}
    current = None
    lines = []
    fenced = False
    saw_fence = False

    def flush():
        nonlocal current, lines, fenced, saw_fence
        if current is None:
            return
        if fenced or not saw_fence:
            raise ValueError(f"Developer returned an incomplete file block: {current}")
        if current in changes:
            raise ValueError(f"Developer returned a duplicate file block: {current}")
        changes[current] = "\n".join(lines).rstrip() + ("\n" if lines else "")
        current, lines, fenced, saw_fence = None, [], False, False

    for line in output.splitlines():
        if current is not None and not fenced and line.startswith("FILE: "):
            flush()
            current = line[6:].strip()
            parsed = PurePosixPath(current)
            if not current or parsed.is_absolute() or ".." in parsed.parts or "\\" in current:
                raise ValueError("Developer returned an unsafe file path")
            safe_path(current)
        elif current is not None and line.strip().startswith("```"):
            fenced = not fenced
            saw_fence = True
        elif current is not None and fenced:
            lines.append(line)
        elif line.startswith("FILE: "):
            current = line[6:].strip()
            parsed = PurePosixPath(current)
            if not current or parsed.is_absolute() or ".." in parsed.parts or "\\" in current:
                raise ValueError("Developer returned an unsafe file path")
            safe_path(current)

    flush()
    if not changes:
        raise ValueError("Developer returned no parseable file changes")
    return changes


def developer(state: CodingState) -> dict:
    snapshots = []
    selected_files = list(dict.fromkeys([
        *state.get("changed_files", []),
        *select_relevant_files(state["task"], state["plan"]),
    ]))
    for name in selected_files:
        try:
            snapshots.append("--- " + name + " ---\n" + read_file(name)[:4000])
        except (OSError, UnicodeError, ValueError):
            continue

    prompt = (
        "Project guidelines:\n"
        + project_guidelines()
        + "\nProject analysis:\n"
        + state.get("project_context", "")
        + "\nTask:\n"
        + state["task"]
        + "\nPlan:\n"
        + state["plan"]
        + "\nReviewer and test feedback:\n"
        + state.get("review_feedback", "")
        + "\nCurrent files:\n"
        + "\n".join(snapshots)
        + "\nReturn each complete file using FILE: relative/path then a fenced code block. "
        "No explanations, absolute paths, or parent-directory traversal."
    )
    output = ask(
        "You are a careful software engineer working on a real codebase. Follow project "
        "guidelines and existing conventions. Write natural, idiomatic code. Avoid unnecessary "
        "comments, boilerplate, over-engineering, and unrelated formatting changes. Make the "
        "smallest complete change and include tests when appropriate.",
        prompt,
    )

    changes = _parse_file_changes(output)
    original_files = dict(state.get("original_files", {}))
    for name in changes:
        if name not in original_files:
            path = safe_path(name)
            original_files[name] = path.read_text(encoding="utf-8") if path.is_file() else None

    apply_file_changes(changes, original_files)
    changed_files = list(dict.fromkeys([*state.get("changed_files", []), *changes]))

    return {
        "changed_files": changed_files,
        "original_files": original_files,
    }


def reviewer(state: CodingState) -> dict:
    content = []
    for name in state.get("changed_files", []):
        content.append("--- " + name + " ---\n" + read_file(name))

    review = ask(
        "You are a strict but practical senior code reviewer. Check correctness, edge cases, "
        "security, consistency, readability, task completion, and the actual test result. "
        "Review every file changed across all iterations. Reject unnecessary comments, boilerplate, "
        "over-engineering, and unrelated changes. Approve only if the implementation meets the "
        "task and tests passed, or tests were explicitly not applicable. End with exactly "
        "VERDICT: APPROVED or VERDICT: CHANGES_REQUESTED.",
        "Project guidelines:\n"
        + project_guidelines()
        + "\nTask:\n"
        + state["task"]
        + "\nPlan:\n"
        + state["plan"]
        + "\nChanged files across all iterations:\n"
        + "\n".join(content)
        + "\nAutomated test result:\n"
        + str(state.get("test_result", {})),
    )
    approved = review.strip().endswith("VERDICT: APPROVED")
    test_status = state.get("test_result", {}).get("status")
    if test_status != "passed":
        approved = False
        review += f"\n\nDeterministic test gate: approval blocked because test status is {test_status!r}; only passed tests permit approval."
    return {
        "review_feedback": review,
        "approved": approved,
        "iteration": state.get("iteration", 0) + 1,
    }

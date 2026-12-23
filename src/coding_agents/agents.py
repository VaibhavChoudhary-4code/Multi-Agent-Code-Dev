from pathlib import PurePosixPath

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from .config import OLLAMA_BASE_URL, OLLAMA_MODEL
from .state import CodingState
from .tools import list_files, read_file, write_file

llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL, temperature=0)


def ask(system: str, prompt: str) -> str:
    response = llm.invoke([SystemMessage(content=system), HumanMessage(content=prompt)])
    return str(response.content)


def planner(state: CodingState) -> dict:
    plan = ask("You are a senior software architect. Create a concise ordered plan, identify files and tests. Do not write code.",
               "Task:\n" + state["task"] + "\nWorkspace files:\n" + str(list_files()))
    return {"plan": plan, "iteration": 0, "approved": False, "review_feedback": ""}


def developer(state: CodingState) -> dict:
    snapshots = []
    for name in list_files()[:25]:
        try:
            snapshots.append("--- " + name + " ---\n" + read_file(name)[:10000])
        except (OSError, UnicodeError, ValueError):
            continue
    prompt = ("Task:\n" + state["task"] + "\nPlan:\n" + state["plan"] +
              "\nReviewer feedback:\n" + state.get("review_feedback", "") +
              "\nCurrent files:\n" + "\n".join(snapshots) +
              "\nReturn each complete file using FILE: relative/path then a fenced code block. "
              "No explanations, absolute paths, or parent-directory traversal.")
    output = ask("You are a careful software engineer. Make the smallest complete change. Include tests when appropriate.", prompt)
    changed = []
    current = None
    lines = []
    fenced = False

    def flush():
        nonlocal current, lines
        if current is not None:
            write_file(current, "\n".join(lines).rstrip() + "\n")
            changed.append(current)
        current, lines = None, []

    for line in output.splitlines():
        if line.startswith("FILE: "):
            flush()
            current = line[6:].strip()
            parsed = PurePosixPath(current)
            if not current or parsed.is_absolute() or ".." in parsed.parts or "\\" in current:
                raise ValueError("Developer returned an unsafe file path")
            fenced = False
        elif current is not None and line.strip().startswith("```"):
            fenced = not fenced
        elif current is not None and fenced:
            lines.append(line)
    flush()
    if not changed:
        raise ValueError("Developer returned no parseable file changes")
    return {"changed_files": changed}


def reviewer(state: CodingState) -> dict:
    content = []
    for name in state.get("changed_files", []):
        content.append("--- " + name + " ---\n" + read_file(name))
    review = ask("You are a strict code reviewer. Check correctness, edge cases, security and task completion. End with exactly VERDICT: APPROVED or VERDICT: CHANGES_REQUESTED.",
                 "Task:\n" + state["task"] + "\nPlan:\n" + state["plan"] + "\nChanges:\n" + "\n".join(content))
    approved = "VERDICT: APPROVED" in review
    return {"review_feedback": review, "approved": approved, "iteration": state.get("iteration", 0) + 1}

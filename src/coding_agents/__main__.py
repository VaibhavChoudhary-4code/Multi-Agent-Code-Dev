from .config import WORKSPACE_DIR
from .graph import build_graph
from .workspace import format_workspace_diff


def read_task() -> str | None:
    print("Enter your task. You can paste multiple lines.")
    print("Finish the task with END. Enter EXIT or QUIT to close the session.\n")
    lines = []
    while True:
        try:
            line = input("> " if not lines else "")
        except EOFError:
            return None

        command = line.strip().lower()
        if not lines and command in {"exit", "quit"}:
            return None
        if line.strip() == "END":
            return "\n".join(lines).strip()
        lines.append(line)


def print_result(result: dict) -> None:
    if result.get("analysis_report"):
        print("\nREAD-ONLY PROJECT ANALYSIS\n")
        print(result["analysis_report"])
        print("\nNo workspace files were modified by this analysis run.")
        return

    print("\nPROJECT ANALYSIS")
    print(result.get("project_context", "(not available)")[:5000])
    print("\nPLAN")
    print(result.get("plan", ""))
    print("\nCHANGED FILES")
    for name in result.get("changed_files", []):
        print("-", name)

    print("\nCHANGE DIFF")
    diff = format_workspace_diff(result.get("original_files", {}))
    print(diff or "No remaining workspace differences.")

    print("\nTEST RESULT")
    test_result = result.get("test_result", {})
    print("Status:", test_result.get("status", "not run"))
    print(test_result.get("output") or test_result.get("reason", ""))
    print("\nREVIEW")
    print(result.get("review_feedback", ""))
    if result.get("rolled_back"):
        print("\nChanges were rolled back because the review did not approve them.")
    print("\nSTATUS:", "Approved by reviewer" if result.get("approved") else "Not approved; inspect the report")


def main() -> None:
    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    print("Multi-Agent Code Dev")
    print("Workspace:", WORKSPACE_DIR)
    print("Use a disposable workspace. Review generated changes before merging or deploying.\n")

    graph = build_graph()
    while True:
        task = read_task()
        if task is None:
            print("\nExiting Multi-Agent Code Dev.")
            return
        if not task:
            print("No task provided. Please enter a task or EXIT to close the session.\n")
            continue

        try:
            result = graph.invoke({"task": task})
        except KeyboardInterrupt:
            print("\nTask interrupted. Returning to the task prompt.\n")
            continue
        except Exception as exc:
            print(f"\nTask failed: {exc}")
            print("The session is still running; you can submit another task.\n")
            continue

        print_result(result)
        print("\n" + "-" * 60 + "\n")


if __name__ == "__main__":
    main()

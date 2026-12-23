from .config import WORKSPACE_DIR
from .graph import build_graph
from .workspace import format_workspace_diff


def read_task() -> str | None:
    try:
        task = input("Task (EXIT or QUIT to close): ").strip()
    except EOFError:
        return None
    return None if task.lower() in {"exit", "quit"} else task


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
    print("Enter one task per line. Press Enter to run it; use EXIT or QUIT to close.\n")

    graph = build_graph()
    while True:
        task = read_task()
        if task is None:
            print("\nExiting Multi-Agent Code Dev.")
            return
        if not task:
            continue

        try:
            result = graph.invoke({"task": task})
        except KeyboardInterrupt:
            print("\nTask interrupted. Returning to the task prompt.\n")
            continue
        print_result(result)
        print("\n" + "-" * 60 + "\n")


if __name__ == "__main__":
    main()

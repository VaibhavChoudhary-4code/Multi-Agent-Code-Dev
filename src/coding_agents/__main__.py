from .config import WORKSPACE_DIR
from .graph import build_graph
from .workspace import format_workspace_diff


def main() -> None:
    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    print("Multi-Agent Code Dev")
    print("Workspace:", WORKSPACE_DIR)
    print("Use a disposable workspace. Review generated changes before merging or deploying.\n")

    task = input("Describe the coding task: ").strip()
    if not task:
        print("No task provided.")
        return

    result = build_graph().invoke({"task": task})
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


if __name__ == "__main__":
    main()

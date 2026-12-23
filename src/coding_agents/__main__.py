from .config import WORKSPACE_DIR
from .graph import build_graph


def main() -> None:
    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    print("Local Multi-Agent Coding System")
    print("Workspace:", WORKSPACE_DIR)
    print("Use a disposable workspace and review generated changes before execution.\n")
    task = input("Describe the coding task: ").strip()
    if not task:
        print("No task provided.")
        return
    result = build_graph().invoke({"task": task})
    print("\nPLAN\n", result.get("plan", ""))
    print("\nCHANGED FILES\n", "\n".join(result.get("changed_files", [])))
    print("\nREVIEW\n", result.get("review_feedback", ""))
    print("\nSTATUS:", "Approved by reviewer" if result.get("approved") else "Not approved; inspect manually")


if __name__ == "__main__":
    main()

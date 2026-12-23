import builtins

from coding_agents import __main__ as cli


def test_read_task_returns_entered_task(monkeypatch):
    monkeypatch.setattr(builtins, "input", lambda prompt="": "Investigate the workflow")

    assert cli.read_task() == "Investigate the workflow"


def test_read_task_returns_none_for_exit(monkeypatch):
    monkeypatch.setattr(builtins, "input", lambda prompt="": "exit")

    assert cli.read_task() is None


def test_read_task_returns_none_for_quit(monkeypatch):
    monkeypatch.setattr(builtins, "input", lambda prompt="": "QUIT")

    assert cli.read_task() is None


def test_read_task_returns_none_on_eof(monkeypatch):
    def raise_eof(prompt=""):
        raise EOFError

    monkeypatch.setattr(builtins, "input", raise_eof)

    assert cli.read_task() is None


def test_main_processes_multiple_tasks_until_exit(tmp_path, monkeypatch):
    tasks = iter(["first task", "second task", "quit"])
    invocations = []

    class FakeGraph:
        def invoke(self, state):
            invocations.append(state["task"])
            return {"analysis_report": f"Report for {state['task']}"}

    monkeypatch.setattr(cli, "WORKSPACE_DIR", tmp_path)
    monkeypatch.setattr(cli, "build_graph", FakeGraph)
    monkeypatch.setattr(builtins, "input", lambda prompt="": next(tasks))

    cli.main()

    assert invocations == ["first task", "second task"]

from coding_agents import agents, tools


def test_developer_accumulates_changed_files_across_iterations(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    monkeypatch.setattr(agents, "select_relevant_files", lambda task, plan: [])
    outputs = iter([
        "FILE: first.py\n```python\nvalue = 1\n```",
        "FILE: second.py\n```python\nvalue = 2\n```",
    ])
    monkeypatch.setattr(agents, "ask", lambda system, prompt: next(outputs))

    first = agents.developer({"task": "add files", "plan": "create two files"})
    second = agents.developer({
        "task": "add files",
        "plan": "create two files",
        "changed_files": first["changed_files"],
        "original_files": first["original_files"],
    })

    assert first["changed_files"] == ["first.py"]
    assert second["changed_files"] == ["first.py", "second.py"]
    assert second["original_files"] == {"first.py": None, "second.py": None}

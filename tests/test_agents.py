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


def test_developer_includes_prior_changes_even_when_not_selected(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)
    monkeypatch.setattr(agents, "select_relevant_files", lambda task, plan: [])
    prior = tmp_path / "prior.py"
    prior.write_text("value = 'from earlier iteration'\n", encoding="utf-8")
    prompts = []

    def fake_ask(system, prompt):
        prompts.append(prompt)
        return "FILE: next.py\n```python\nvalue = 2\n```"

    monkeypatch.setattr(agents, "ask", fake_ask)
    agents.developer({
        "task": "continue implementation",
        "plan": "update related files",
        "changed_files": ["prior.py"],
        "original_files": {"prior.py": "value = 'original'\n"},
    })

    assert "--- prior.py ---\nvalue = 'from earlier iteration'" in prompts[0]


def test_file_change_parser_preserves_file_marker_inside_source(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)

    changes = agents._parse_file_changes(
        "FILE: example.py\n```python\ntext = 'FILE: this is source content'\n```"
    )

    assert changes == {"example.py": "text = 'FILE: this is source content'\n"}


def test_file_change_parser_accepts_empty_file(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)

    changes = agents._parse_file_changes("FILE: empty.txt\n```text\n```")

    assert changes == {"empty.txt": ""}


def test_file_change_parser_rejects_duplicate_paths(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE_DIR", tmp_path)

    output = (
        "FILE: same.py\n```python\nfirst = 1\n```\n"
        "FILE: same.py\n```python\nsecond = 2\n```"
    )
    try:
        agents._parse_file_changes(output)
    except ValueError as exc:
        assert "duplicate file block" in str(exc)
    else:
        raise AssertionError("Duplicate file blocks must be rejected")

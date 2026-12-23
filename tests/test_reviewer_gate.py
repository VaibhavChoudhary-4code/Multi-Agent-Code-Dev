from coding_agents import agents


def test_reviewer_cannot_approve_failed_tests(monkeypatch):
    monkeypatch.setattr(agents, "ask", lambda system, prompt: "Looks good. VERDICT: APPROVED")

    result = agents.reviewer({
        "task": "change a function",
        "plan": "update function",
        "changed_files": [],
        "test_result": {"status": "failed"},
    })

    assert result["approved"] is False
    assert "Deterministic test gate" in result["review_feedback"]


def test_reviewer_can_approve_only_after_tests_pass(monkeypatch):
    monkeypatch.setattr(agents, "ask", lambda system, prompt: "Looks good. VERDICT: APPROVED")

    result = agents.reviewer({
        "task": "change a function",
        "plan": "update function",
        "changed_files": [],
        "test_result": {"status": "passed"},
    })

    assert result["approved"] is True

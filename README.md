# Multi-Agent Code Dev

A local-first coding assistant that coordinates three focused agents with your local Ollama model.

## Architecture

```text
User task
   |
Project Analyzer
   |
Planner Agent
   |
Developer Agent
   |
Automated Test Runner
   |
Reviewer Agent
   |---- changes requested ----> Developer Agent (bounded retry)
   |---- still not approved ----> Roll back agent changes
   |
Approved changes remain in workspace
```

### Responsibilities

- **Project Analyzer:** inventories the workspace, identifies file types, and reads project guidance and common build manifests.
- **Planner:** proposes a small implementation plan based on the task and analyzed project.
- **Developer:** creates or updates files while following `AGENTS.md` and existing project conventions.
- **Test Runner:** currently detects Python projects and runs `python -m pytest -q` without invoking a shell.
- **Reviewer:** considers changed files and test output, then approves or requests a bounded revision.
- **Rollback:** restores original file contents and removes newly created files if the final review does not approve the change.

## Project layout

```text
.
├── .github/workflows/ci.yml
├── src/coding_agents/
│   ├── __init__.py
│   ├── __main__.py
│   ├── agents.py
│   ├── config.py
│   ├── graph.py
│   ├── project_analyzer.py
│   ├── state.py
│   ├── test_runner.py
│   ├── tools.py
│   └── workspace.py
├── tests/
│   ├── test_graph.py
│   ├── test_tools.py
│   └── test_workspace.py
├── AGENTS.md
├── CONTRIBUTING.md
├── pyproject.toml
└── README.md
```

## Requirements

- Python 3.11 or newer
- Ollama installed and running locally
- A code model available in Ollama; default is `qwen2.5-coder:7b`

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
```

Install the project and development tools:

```bash
python -m pip install -e ".[dev]"
ollama pull qwen2.5-coder:7b
```

Copy `.env.example` to `.env` and adjust the settings. Then run:

```bash
python -m coding_agents
```

The default workspace is `./workspace`. Point `WORKSPACE_DIR` at a disposable checkout of the project you want the agents to work on.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local Ollama endpoint |
| `OLLAMA_MODEL` | `qwen2.5-coder:7b` | Model used by the agents |
| `WORKSPACE_DIR` | `./workspace` | Project directory the agents may read and modify |
| `MAX_REVIEW_ITERATIONS` | `2` | Maximum review cycles |
| `COMMAND_TIMEOUT_SECONDS` | `300` | Test execution timeout |

## Run tests

```bash
python -m pytest -q
```

GitHub Actions runs the same Python test suite on pushes and pull requests.

## Safety and current limitations

- File access is restricted to the configured workspace path.
- If the final review does not approve changes, original text files are restored and newly created files are removed.
- Test execution currently supports Python projects with pytest only.
- Test commands run as the current local user. `shell=False` avoids shell-string interpretation, but **this is not a security sandbox**. Run against disposable, trusted workspaces until isolated execution is implemented.
- The agents do not commit, push, or open pull requests.
- The reviewer is an LLM and can miss defects. A model approval is not a security or correctness guarantee.
- Java, Maven, Gradle, Node, Go and other project-specific test adapters are future work; the analyzer can identify files, but it does not yet execute those ecosystems' test commands.
- The current Developer applies generated file blocks directly. A fully atomic multi-file patch transaction and diff approval UI are still future work.

Never point the system at a production checkout or a repository containing secrets. Review diffs and test results before accepting changes.

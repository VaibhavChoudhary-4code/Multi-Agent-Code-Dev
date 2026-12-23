# Multi-Agent Code Dev

A local-first coding assistant that coordinates a project analyzer, planner, developer and reviewer using a local Ollama model.

## Workflow

```text
User task
   |
Project Analyzer
   |
Planner
   |
Developer
   |
Test Runner (Docker sandbox by default)
   |
Reviewer (deterministic test gate)
   |---- changes requested ----> Developer (bounded retry)
   |---- still not approved ----> Rollback
   |
Approved changes remain in workspace
```

The reviewer cannot approve a change unless the test runner reports `passed`. Missing tools, unconfigured tests, failures and timeouts block approval.

## Project layout

```text
.
├── .github/workflows/ci.yml
├── src/coding_agents/
│   ├── runners/
│   │   ├── registry.py
│   │   ├── execution.py
│   │   └── sandbox.py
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
├── AGENTS.md
├── CONTRIBUTING.md
├── pyproject.toml
└── README.md
```

## Requirements

- Python 3.11 or newer
- Ollama installed and running locally
- A code model available in Ollama; default is `qwen2.5-coder:7b`
- Docker Engine or Docker Desktop for sandboxed test execution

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

Copy `.env.example` to `.env`, adjust the settings, and start the interactive CLI:

```bash
python -m coding_agents
```

The CLI stays open for multiple tasks in the same process:

- Enter one task on a line and press Enter to run it immediately; no `END` command is needed.
- After the result is printed, the CLI returns to the task prompt.
- Enter `EXIT` or `QUIT` to close the session, or press Ctrl+D.
- Each task is submitted as a single line.

The default workspace is `./workspace`. Set `WORKSPACE_DIR` to a disposable checkout of the project you want the agents to work on.

## Test execution and sandbox

Docker isolation is enabled by default. The runner uses ecosystem-specific images and applies these controls:

- No network access from the test container.
- Read-only container root filesystem, with the project workspace mounted for test/build output.
- Dropped Linux capabilities and `no-new-privileges`.
- Process, memory and CPU limits.
- A bounded execution timeout.

The default images are generic runtime images. Because the sandbox has no network access, project dependencies must already be available in the image or in the mounted workspace. The runner checks for pytest and the selected Node package manager and reports a missing prerequisite as `unavailable`, rather than presenting it as a test failure. Maven and Gradle builds also need their dependencies cached in the configured image or workspace. For repeatable use, build project-specific images with dependencies preinstalled and configure the image variables below. The current implementation does not build or populate those images automatically.

If Docker is unavailable, test execution returns `unavailable`; it does not silently fall back to running project tests on the host. Setting `TEST_SANDBOX_ENABLED=false` explicitly opts into host execution and removes the container isolation boundary.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local Ollama endpoint |
| `OLLAMA_MODEL` | `qwen2.5-coder:7b` | Model used by the agents |
| `OLLAMA_NUM_CTX` | `8192` | Runtime context window requested from Ollama |
| `WORKSPACE_DIR` | `./workspace` | Project directory the agents may read and modify |
| `MAX_REVIEW_ITERATIONS` | `2` | Maximum review cycles |
| `COMMAND_TIMEOUT_SECONDS` | `300` | Test execution timeout |
| `TEST_SANDBOX_ENABLED` | `true` | Run tests inside Docker by default |
| `SANDBOX_PYTHON_IMAGE` | `python:3.11-slim` | Python test image |
| `SANDBOX_MAVEN_IMAGE` | `maven:3.9-eclipse-temurin-21` | Maven test image |
| `SANDBOX_GRADLE_IMAGE` | `gradle:8-jdk21` | Gradle test image |
| `SANDBOX_NODE_IMAGE` | `node:22-slim` | Node test image |
| `SANDBOX_GO_IMAGE` | `golang:1.23` | Go test image |

## Supported test detection

- Python: `python -m pytest -q`
- Maven: `mvn -B test` or the Maven wrapper
- Gradle: `gradle test` or the Gradle wrapper
- Node: the package manager selected from `packageManager` or lockfiles (npm, Yarn or pnpm); a `test` script is required
- Go: `go test ./...`

The runner uses argument arrays and `shell=False`. Windows wrapper commands are detected separately; the Docker sandbox invokes POSIX wrappers inside Linux containers.

## Run tests

```bash
python -m pytest -q
```

GitHub Actions runs Ruff and the Python unit test suite. It does not currently run Docker integration tests or validate the configured runtime images.

## Current limitations

- File relevance selection combines path-name matching with a bounded content sample. It is not semantic or AST-based dependency retrieval.
- The project analyzer inventories files and common manifests; it does not yet build a complete dependency or architecture graph.
- Multi-file writes are staged and restored if a replacement fails. This is rollback-safe under ordinary process errors, not a filesystem-wide atomic transaction if the machine loses power mid-commit.
- The agents do not commit, push or open pull requests.
- The LLM reviewer can miss defects. A model approval is not a security or correctness guarantee.
- The Docker sandbox isolates test commands, not the Ollama model process or the agent process that edits the workspace. Use a disposable workspace and do not point the application at production checkouts or repositories containing secrets.

Review generated diffs and test results before accepting changes.

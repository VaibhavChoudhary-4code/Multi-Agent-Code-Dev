# Multi-Agent Coding System

A local-first coding assistant using LangGraph and Ollama. It contains three agents: Planner, Developer, and Reviewer.

## Requirements
- Python 3.11+
- Ollama running locally
- Ollama model qwen2.5-coder:7b (configurable)

## Setup

    python -m venv .venv

Activate the environment, then run:

    pip install -e .
    ollama pull qwen2.5-coder:7b
    python -m coding_agents

Copy .env.example to .env to customize configuration. The default workspace is ./workspace.

## Workflow
1. Planner creates an implementation plan.
2. Developer proposes file changes in the configured workspace.
3. Reviewer checks the changes and can request another iteration.

The agents do not push to GitHub or run shell commands. Review generated files and test them before using them in a real project. Start with a disposable workspace.
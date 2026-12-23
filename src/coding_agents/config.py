import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b")
WORKSPACE_DIR = Path(os.getenv("WORKSPACE_DIR", "./workspace")).resolve()
MAX_REVIEW_ITERATIONS = max(1, int(os.getenv("MAX_REVIEW_ITERATIONS", "2")))
COMMAND_TIMEOUT_SECONDS = max(10, int(os.getenv("COMMAND_TIMEOUT_SECONDS", "300")))

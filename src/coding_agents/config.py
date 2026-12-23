import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b")
OLLAMA_NUM_CTX = max(1024, int(os.getenv("OLLAMA_NUM_CTX", "8192")))
SOURCE_DIR = Path(os.getenv("SOURCE_DIR", Path(__file__).resolve().parents[2])).resolve()
WORKSPACE_DIR = Path(os.getenv("WORKSPACE_DIR", "./workspace")).resolve()
MAX_REVIEW_ITERATIONS = max(1, int(os.getenv("MAX_REVIEW_ITERATIONS", "2")))
COMMAND_TIMEOUT_SECONDS = max(10, int(os.getenv("COMMAND_TIMEOUT_SECONDS", "300")))
TEST_SANDBOX_ENABLED = os.getenv("TEST_SANDBOX_ENABLED", "true").lower() in {"1", "true", "yes"}
SANDBOX_IMAGES = {
    "python": os.getenv("SANDBOX_PYTHON_IMAGE", "python:3.11-slim"),
    "maven": os.getenv("SANDBOX_MAVEN_IMAGE", "maven:3.9-eclipse-temurin-21"),
    "gradle": os.getenv("SANDBOX_GRADLE_IMAGE", "gradle:8-jdk21"),
    "node": os.getenv("SANDBOX_NODE_IMAGE", "node:22-slim"),
    "go": os.getenv("SANDBOX_GO_IMAGE", "golang:1.23"),
}

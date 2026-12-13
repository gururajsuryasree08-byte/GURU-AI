import os
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
DEFAULT_PROVIDER = os.getenv("GURU_PROVIDER", "gemini").strip().lower()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_STEPS = int(os.getenv("GURU_MAX_STEPS", "7"))
SEARCH_LIMIT = int(os.getenv("GURU_SEARCH_LIMIT", "5"))

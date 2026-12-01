import os
from dotenv import load_dotenv

# ✅ LOAD ENV FILE (CRITICAL)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(dotenv_path=os.path.join(BASE_DIR, "..", ".env"))

def _safe_int(value, default):
    try:
        return int(value)
    except Exception:
        return default


def _safe_float(value, default):
    try:
        return float(value)
    except Exception:
        return default
    
class Settings:
    """
    PURPOSE:
    - Central configuration for system
    - Avoid hardcoding values across files
    """

    # ------------------ ENGINE ------------------ #
    MAX_ITERATIONS = _safe_int(os.getenv("SHE_MAX_ITER"), 12)

    # ------------------ AI ------------------ #
    # OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

    # OPENAI_MODEL = os.getenv("SHE_OPENAI_MODEL", "gpt-4o-mini")
    OLLAMA_MODEL = os.getenv("SHE_OLLAMA_MODEL", "mistral")

    # ------------------ TIMEOUTS ------------------ #
    LLM_TIMEOUT = _safe_int(os.getenv("SHE_LLM_TIMEOUT", 300), 300)
    TEST_TIMEOUT = _safe_int(os.getenv("SHE_TEST_TIMEOUT"), 5)
    LINT_TIMEOUT = _safe_int(os.getenv("SHE_LINT_TIMEOUT"), 5)
    TYPE_TIMEOUT = _safe_int(os.getenv("SHE_TYPE_TIMEOUT"), 8)
    SECURITY_TIMEOUT = _safe_int(os.getenv("SHE_SECURITY_TIMEOUT"), 8)
    HISTORY_LIMIT = _safe_int(os.getenv("SHE_HISTORY_LIMIT"), 200)
    HISTORY_PATH = os.getenv("SHE_HISTORY_PATH", "memory/history.json")
    CONTEXT_ITEMS = _safe_int(os.getenv("SHE_CONTEXT_ITEMS"), 15)
    
    # ------------------ DEBUG ------------------ #
    DEBUG = os.getenv("SHE_DEBUG", "false").strip().lower() == "true"
    
    # ------------------ SAFETY ------------------ #
    MAX_CHANGE_RATIO = _safe_float(os.getenv("SHE_MAX_CHANGE_RATIO"), 0.4)

    # ------------------ FEATURE FLAGS ------------------ #
    ENABLE_MEMORY = os.getenv("SHE_ENABLE_MEMORY", "true").lower() == "true"
    ENABLE_SECURITY_SCAN = os.getenv("SHE_ENABLE_SECURITY", "true").lower() == "true"
    ENABLE_TYPE_CHECK = os.getenv("SHE_ENABLE_TYPE", "true").lower() == "true"
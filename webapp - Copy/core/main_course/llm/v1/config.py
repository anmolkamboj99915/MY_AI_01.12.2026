from dotenv import load_dotenv
import os
from pathlib import Path

# ---------------- PATH RESOLUTION ----------------
BASE_DIR = Path(__file__).resolve().parents[4]  # → webapp/
ENV_PATH = BASE_DIR / ".env"

if not ENV_PATH.exists():
    raise FileNotFoundError(f".env file not found at {ENV_PATH}")

# ---------------- LOAD ENV ----------------
load_dotenv(dotenv_path=ENV_PATH, override=True)

# ---------------- LOAD KEYS ----------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini").strip()

# ---------------- VALIDATION ----------------
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is missing")

# ---------------- SAFE DEBUG ----------------
def _mask(key):
    if not key:
        return None
    return key[:4] + "****"



print("DEBUG ENV:")
print("OPENAI:", _mask(OPENAI_API_KEY))
print("OPENROUTER:", _mask(OPENROUTER_API_KEY))
print("MISTRAL:", _mask(MISTRAL_API_KEY))
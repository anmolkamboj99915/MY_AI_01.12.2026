import os
from dotenv import load_dotenv

# Resolve .env path safely (prevents runtime issues in threads / Django)
from pathlib import Path

# Always resolve absolute project root reliably
BASE_DIR = Path(__file__).resolve().parents[3]  # → webapp/
ENV_PATH = BASE_DIR / ".env"

# Load .env safely
if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH, override=True)
else:
    print(f"WARNING: .env file not found at {ENV_PATH}")

# Load API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    print("OPENAI_API_KEY is not set in environment variables")

OPENAI_API_KEY = OPENAI_API_KEY.strip()

# Model config (flexible)
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini").strip()
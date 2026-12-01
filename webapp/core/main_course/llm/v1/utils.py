try:
    from . import config  # FORCE .env load
except Exception as e:
    raise ImportError(f"Config import failed → {e}")

OPENAI_API_KEY = config.OPENAI_API_KEY
OPENROUTER_API_KEY = config.OPENROUTER_API_KEY
MISTRAL_API_KEY = config.MISTRAL_API_KEY

MODEL_NAME = config.MODEL_NAME

# Validate required keys
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY missing in config")
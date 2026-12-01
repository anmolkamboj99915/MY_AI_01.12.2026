import json
import os
import tempfile
import threading
from core.functions.logging.logger import log_error
_LOCK = threading.Lock()
BASE = os.path.dirname(__file__)
PROMPT_PATH = os.path.join(BASE, "prompt_store.json")


def _safe_write(path, data):
    """Atomic write to prevent file corruption"""
    temp_name = None
    try:
        dir_name = os.path.dirname(path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)

        with tempfile.NamedTemporaryFile("w", delete=False, dir=dir_name, encoding="utf-8") as tmp:
            json.dump(data, tmp, indent=2)
            temp_name = tmp.name

        os.replace(temp_name, path)

    except Exception as e:
        log_error(f"[PROMPT_STORE] Write failed → {e}")

        # ✅ cleanup temp file if exists
        if temp_name and os.path.exists(temp_name):
            try:
                os.remove(temp_name)
            except Exception:
                pass


def store_prompt(prompt):
    try:
        with _LOCK:
            data = []

            if os.path.exists(PROMPT_PATH):
                try:
                    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        if not isinstance(data, list):
                            data = []
                except Exception:
                    data = []

            if isinstance(prompt, str) and prompt.strip():
                data.append(prompt.strip())
            else:
                return

            # Keep last 50 only
            _safe_write(PROMPT_PATH, data[-50:])

    except Exception as e:
        log_error(f"[PROMPT_STORE] Store failed → {e}")


def get_best_prompt():
    try:
        with _LOCK:
            if not os.path.exists(PROMPT_PATH):
                return None

            try:
                with open(PROMPT_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if not isinstance(data, list):
                        return None
            except Exception as e:
                log_error(f"[PROMPT_STORE] Read failed (inner) → {e}")
                return None
            return data[-1] if data else None

    except Exception as e:
        log_error(f"[PROMPT_STORE] Read failed → {e}")
        return None
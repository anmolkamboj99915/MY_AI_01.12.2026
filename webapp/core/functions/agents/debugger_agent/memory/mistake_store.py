import os
import json
import threading
import time
from core.functions.logging.logger import log_info, log_error


class MistakeStore:
    """
    Persistent storage for debugger mistakes

    Purpose:
    - Track recurring errors
    - Store fixes
    - Enable pattern learning (frequency-based)

    Storage:
        debugger_agent/memory/mistakes.json
    """

    def __init__(self, storage_path=None, max_items=2000):
        try:
            base_dir = os.path.dirname(__file__)
            self.storage_path = storage_path or os.path.join(base_dir, "mistakes.json")
        except Exception:
            self.storage_path = "mistakes.json"

        try:
            self.max_items = max(int(max_items), 100)
        except Exception:
            self.max_items = 2000

        self._lock = threading.RLock()
        self._cache = None

    # -----------------------------
    # PUBLIC API
    # -----------------------------

    def store(self, error, fix=None):
        try:
            error = self._clean(error)
            fix = self._clean(fix)

            if not error:
                return False

            with self._lock:
                data = self._load()

                key = self._build_key(error)

                index_map = {
                    self._build_key(item.get("error")): item for item in data
                }

                existing = index_map.get(key)

                if existing:
                    existing["frequency"] = existing.get("frequency", 1) + 1
                    existing["last_seen"] = time.time()

                    if fix and (not existing.get("fix") or len(fix) > len(existing.get("fix", ""))):
                        existing["fix"] = fix

                else:
                    data.append({
                        "error": error,
                        "fix": fix or "",
                        "frequency": 1,
                        "created_at": time.time(),
                        "last_seen": time.time()
                    })

                # Trim size
                if len(data) > self.max_items:
                    data = sorted(
                        data,
                        key=lambda x: x.get("frequency", 0),
                        reverse=True
                    )[:self.max_items]

                self._save(data)

            return True

        except Exception as e:
            log_error(f"[MISTAKE_STORE] store failed → {e}")
            return False

    def get_common(self, limit=10):
        try:
            data = self._load()

            sorted_data = sorted(
                data,
                key=lambda x: x.get("frequency", 0),
                reverse=True
            )

            return sorted_data[:limit]

        except Exception as e:
            log_error(f"[MISTAKE_STORE] get_common failed → {e}")
            return []

    def build_context_block(self, limit=10):
        try:
            items = self.get_common(limit)

            if not items:
                return ""

            lines = []
            for item in items:
                err = item.get("error")
                if isinstance(err, str) and err.strip():
                    lines.append(f"- {err.strip()}")

            if not lines:
                return ""

            return (
                "COMMON DEBUGGER FAILURES (LEARNED):\n\n"
                + "\n".join(lines)
            )

        except Exception as e:
            log_error(f"[MISTAKE_STORE] context build failed → {e}")
            return ""

    # -----------------------------
    # INTERNAL
    # -----------------------------

    def _clean(self, text):
        try:
            if not isinstance(text, str):
                return ""
            return text.strip()[:1000]
        except Exception:
            return ""

    def _build_key(self, error):
        try:
            return (
                str(error)
                .lower()
                .strip()
                .replace(".", "")
                .replace(":", "")
            )
        except Exception:
            return ""

    def _load(self):
        if self._cache is not None:
            return list(self._cache)

        if not os.path.exists(self.storage_path):
            self._cache = []
            return []

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                log_error("[MISTAKE_STORE] corrupted data, resetting")
                data = []

            self._cache = data
            return list(data)

        except Exception as e:
            log_error(f"[MISTAKE_STORE] load failed → {e}")
            self._cache = []
            return []

    def _save(self, data):
        try:
            dir_name = os.path.dirname(self.storage_path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)

            temp_path = self.storage_path + ".tmp"

            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

            os.replace(temp_path, self.storage_path)

            self._cache = list(data)

            log_info(f"[MISTAKE_STORE] Stored {len(data)} items")

        except Exception as e:
            log_error(f"[MISTAKE_STORE] save failed → {e}")
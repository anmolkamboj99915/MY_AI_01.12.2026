import json
import os
import threading


class PersistentStore:
    """
    Handles disk persistence for FixMemory.

    - thread-safe
    - deduplicated
    - schema-safe
    - failure-safe
    """

    FILE_NAME = "fix_memory.json"
    MAX_ENTRIES = 5000

    def __init__(self, base_path):
        self.base_path = base_path if isinstance(base_path, str) else "."
        self.path = os.path.join(self.base_path, self.FILE_NAME)
        self._lock = threading.Lock()
        self._ensure_file()

    # ---------------- INIT ----------------

    def _ensure_file(self):
        try:
            directory = os.path.dirname(self.path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)

            if not os.path.exists(self.path):
                with open(self.path, "w", encoding="utf-8") as f:
                    json.dump([], f)
        except Exception:
            pass

    # ---------------- NORMALIZE ----------------

    def _normalize_entry(self, entry):
        try:
            if not isinstance(entry, dict):
                return None

            error = str(entry.get("error", "")).lower().strip()
            fix = str(entry.get("fix", "")).strip()
            success = bool(entry.get("success"))

            if not error or not fix:
                return None

            return {
                "error": error[:500],
                "fix": fix[:2000],
                "success": success
            }
        except Exception:
            return None

    # ---------------- LOAD ----------------

    def load(self):
        try:
            with self._lock:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                if not isinstance(data, list):
                    return []

                cleaned = []
                seen = set()

                for item in data:
                    entry = self._normalize_entry(item)
                    if not entry:
                        continue

                    key = (entry["error"], entry["fix"])
                    if key in seen:
                        continue

                    seen.add(key)
                    cleaned.append(entry)

                    if len(cleaned) >= self.MAX_ENTRIES:
                        break

                return cleaned

        except Exception:
            return []

    # ---------------- SAVE ----------------

    def save(self, data):
        tmp_path = self.path + ".tmp"

        try:
            if not isinstance(data, list):
                return

            seen = set()
            cleaned = []

            for item in data:
                entry = self._normalize_entry(item)
                if not entry:
                    continue

                key = (entry["error"], entry["fix"])
                if key in seen:
                    continue

                seen.add(key)
                cleaned.append(entry)

            trimmed = cleaned[-self.MAX_ENTRIES:]

            with self._lock:
                with open(tmp_path, "w", encoding="utf-8") as f:
                    json.dump(trimmed, f)

                os.replace(tmp_path, self.path)

        except Exception:
            try:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except Exception:
                pass
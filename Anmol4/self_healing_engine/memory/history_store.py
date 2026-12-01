import json
import os
import tempfile

from core.logger import log_error


class HistoryStore:
    def __init__(self, path="memory/history.json", max_entries=100):
        self.path = path
        self.max_entries = max_entries
        self._ensure_file()

    # ------------------ PUBLIC ------------------ #

    def save(self, entry: dict):
        try:
            data = self._read()

            normalized = self._normalize_entry(entry)

            try:
                last = json.dumps(data[-1], sort_keys=True) if data else None
                current = json.dumps(normalized, sort_keys=True)

                if not data or last != current:
                    data.append(normalized)
            except Exception:
                data.append(normalized)

            if len(data) > self.max_entries:
                data = data[-self.max_entries:]

            self._write(data)

        except Exception as e:
            log_error(f"[HISTORY] Save failed: {e}")

    def load(self) -> list:
        try:
            return self._read()
        except Exception as e:
            log_error(f"[HISTORY] Load failed: {e}")
            return []

    def clear(self):
        try:
            self._write([])
        except Exception as e:
            log_error(f"[HISTORY] Clear failed: {e}")

    # ------------------ INTERNAL ------------------ #

    def _ensure_file(self):
        try:
            directory = os.path.dirname(self.path)

            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)

            if not os.path.exists(self.path):
                with open(self.path, "w", encoding="utf-8") as f:
                    json.dump([], f)

        except Exception as e:
            log_error(f"[HISTORY] Init failed: {e}")

    def _read(self) -> list:
        try:
            self._ensure_file()

            with open(self.path, "r", encoding="utf-8") as f:
                content = f.read().strip()

                if not content:
                    return []

                try:
                    data = json.loads(content)
                except Exception:
                    log_error("[HISTORY] Corrupt JSON detected, resetting file")
                    self._write([])  # ✅ FIX: self-heal file
                    return []

            if isinstance(data, list):
                return data

            return []

        except Exception as e:
            log_error(f"[HISTORY] Read failed: {e}")
            return []

    def _write(self, data: list):
        try:
            dir_name = os.path.dirname(self.path) or "."

            with tempfile.NamedTemporaryFile(
                mode="w",
                delete=False,
                dir=dir_name,
                encoding="utf-8"
            ) as temp_file:

                json.dump(data, temp_file, indent=2)
                temp_path = temp_file.name

            try:
                os.replace(temp_path, self.path)
            except Exception:
                try:
                    os.remove(self.path)
                    os.replace(temp_path, self.path)
                except Exception:
                    raise

        except Exception as e:
            log_error(f"[HISTORY] Write failed: {e}")
            try:
                if 'temp_path' in locals() and os.path.exists(temp_path):
                    os.remove(temp_path)
            except Exception:
                pass

    def _normalize_entry(self, entry: dict) -> dict:
        try:
            if not isinstance(entry, dict):
                return {
                    "code_snapshot": "",
                    "issues": [],
                    "fix": []
                }
            code = entry.get("before") or entry.get("code") or ""
            patches = entry.get("patches") or entry.get("fix") or []
            issues = entry.get("issues") or []

            # ✅ safe serialization
            safe_patches = json.loads(json.dumps(patches, default=str)) if isinstance(patches, list) else str(patches)
            safe_issues = json.loads(json.dumps(issues, sort_keys=True, default=str))

            return {
                "code_snapshot": code[:500],
                "issues": safe_issues,
                "fix": safe_patches[:10] if isinstance(safe_patches, list) else safe_patches
            }

        except Exception:
            return {
                "code_snapshot": "",
                "issues": [],
                "fix": []
            }
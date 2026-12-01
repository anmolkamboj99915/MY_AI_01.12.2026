import json
import os
import threading
import time
import copy

from core.functions.logging.logger import log_info, log_error


class MilestoneTracker:
    """
    Tracks project progress across strategy phases
    """

    def __init__(self, project_root=None):
        self.project_root = project_root
        self.file_path = self._resolve_path()
        self._lock = threading.Lock()
        self._cache = None

    def _resolve_path(self):
        try:
            if not self.project_root or not isinstance(self.project_root, str):
                log_error("[MILESTONE] Invalid project root")
                return None

            return os.path.join(self.project_root, "project_progress.json")

        except Exception as e:
            log_error(f"[MILESTONE] Path resolve failed → {e}")
            return None

    def _load(self):
        with self._lock:
            if self._cache is not None:
                return copy.deepcopy(self._cache)  # ✅ FIXED

            if not self.file_path or not os.path.exists(self.file_path):
                self._cache = {"completed": []}
                return copy.deepcopy(self._cache)

            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                if not isinstance(data, dict):
                    data = {}

                if not isinstance(data.get("completed"), list):
                    data["completed"] = []

                self._cache = data
                return copy.deepcopy(data)

            except Exception as e:
                log_error(f"[MILESTONE] Load failed → {e}")
                self._cache = {"completed": []}
                return copy.deepcopy(self._cache)

    def _save(self, data):
        if not self.file_path:
            return

        with self._lock:
            try:
                dir_name = os.path.dirname(self.file_path)
                if dir_name:
                    os.makedirs(dir_name, exist_ok=True)

                temp_path = self.file_path + ".tmp"

                with open(temp_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)

                os.replace(temp_path, self.file_path)

                self._cache = data

            except Exception as e:
                log_error(f"[MILESTONE] Save failed → {e}")

    def _normalize_phase(self, phase):
        return str(phase).strip().lower()

    def mark_completed(self, phase):
        if not isinstance(phase, str) or not phase.strip():
            return

        phase_norm = self._normalize_phase(phase)

        data = self._load()
        completed = data.get("completed", [])

        if phase_norm not in completed:
            completed.append(phase_norm)

        data["completed"] = completed
        data["last_updated"] = time.time()

        self._save(data)

        log_info(f"[MILESTONE] Completed → {phase}")

    def is_completed(self, phase):
        phase_norm = self._normalize_phase(phase)

        data = self._load()  # ✅ FIX (no external lock)
        completed = data.get("completed", [])

        return phase_norm in completed

    def get_next_phase(self, strategy):
        try:
            if not isinstance(strategy, dict):
                return None

            data = self._load()  # ✅ FIX
            completed = data.get("completed", [])

            phases = strategy.get("order") or [
                k for k in strategy.keys() if k != "order"
            ]

            for phase in phases:
                if self._normalize_phase(phase) not in completed:
                    steps = strategy.get(phase)
                    steps = steps if isinstance(steps, list) else []

                    return {
                        "phase": phase,
                        "steps": steps
                    }

            return None

        except Exception as e:
            log_error(f"[MILESTONE] Next phase failed → {e}")
            return None

    def get_progress(self):
        data = self._load()  # ✅ FIX
        return data if isinstance(data, dict) else {}
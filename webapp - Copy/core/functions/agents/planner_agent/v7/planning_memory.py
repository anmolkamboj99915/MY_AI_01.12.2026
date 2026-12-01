import copy
import json
import os
import threading
import tempfile
from datetime import datetime
from typing import Dict, Any, List


_MEMORY_LOCK = threading.Lock()


class PlanningMemory:
    """
    Long-term memory for planner.

    Stores:
    - past plans
    - strategy usage
    - risk patterns

    SAFE:
    - thread-safe
    - crash-resistant
    """

    def __init__(self):
        base_path = os.path.dirname(
            os.path.dirname(
                os.path.dirname(
                    os.path.dirname(__file__)
                )
            )
        )

        self.memory_path = os.path.join(
            base_path,
            "memory",
            "planner_agent_memory",
            "planner_memory",
            "planning_memory.json"
        )

        self._ensure_file()

    # ---------------------------
    # CORE STORAGE
    # ---------------------------

    def store(self, record: Dict[str, Any]):
        if not isinstance(record, dict):
            return

        safe_record = self._sanitize(record)

        with _MEMORY_LOCK:
            data = self._read()

            data["plans"].append({
                "timestamp": datetime.utcnow().isoformat(),
                **safe_record
            })
            if not isinstance(data.get("meta"), dict):
                data["meta"] = {}

            data["meta"]["last_updated"] = datetime.utcnow().isoformat()

            # limit memory size (avoid bloat)
            data["plans"] = data["plans"][-100:]

            self._safe_write(data)

    def get_recent(self, limit: int = 5) -> List[Dict[str, Any]]:
        with _MEMORY_LOCK:
            data = self._read()
            plans = data.get("plans", [])
            return plans[-limit:] if isinstance(plans, list) else []

    # ---------------------------
    # INTERNAL
    # ---------------------------

    def _sanitize(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Remove heavy / unsafe fields
        """
        safe = {}

        allowed_keys = [
            "goal",
            "strategy",
            "risk",
            "resources",
            "features",
            "metadata"
        ]

        for k in allowed_keys:
            v = record.get(k)
            if v is not None:
                safe[k] = copy.deepcopy(v)

        return safe

    def _ensure_file(self):
        try:
            os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)

            if not os.path.exists(self.memory_path):
                with open(self.memory_path, "w", encoding="utf-8") as f:
                    json.dump(self._default_data(), f, indent=2)

        except Exception:
            pass

    def _read(self) -> Dict[str, Any]:
        try:
            with open(self.memory_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict):
                raise ValueError

            if "plans" not in data or not isinstance(data["plans"], list):
                raise ValueError
            if "meta" in data and not isinstance(data["meta"], dict):
                raise ValueError

            return data

        except Exception:
            data = self._default_data()
            try:
                self._safe_write(data)
            except Exception:
                pass
            return data

    def _safe_write(self, data: Dict[str, Any]):
        try:
            dir_name = os.path.dirname(self.memory_path)

            with tempfile.NamedTemporaryFile(
                "w",
                delete=False,
                dir=dir_name,
                encoding="utf-8"
            ) as tmp:
                json.dump(data, tmp, indent=2)
                temp_name = tmp.name

            os.replace(temp_name, self.memory_path)

        except Exception:
            pass

    def _default_data(self) -> Dict[str, Any]:
        return {
            "plans": [],
            "meta": {
                "version": "1.0",
                "last_updated": datetime.utcnow().isoformat()
            }
        }
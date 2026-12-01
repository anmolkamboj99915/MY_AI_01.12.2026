import copy
import json
import os
import threading
import uuid
import tempfile
from datetime import datetime

from core.functions.logging.logger import log_info, log_error


_MEMORY_LOCK = threading.Lock()


class GoalMemoryHandler:
    def __init__(self):
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        self.memory_path = os.path.join(
            base_path,
            "memory",
            "planner_agent_memory",
            "planner_memory",
            "goal_memory.json"
        )

        self._ensure_file()

    # ---------------------------
    # Internal Helpers
    # ---------------------------

    def _default_data(self):
        return {
            "goals": [],
            "meta": {
                "version": "1.0",
                "last_updated": None
            }
        }

    def _ensure_file(self):
        try:
            os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)

            if not os.path.exists(self.memory_path):
                with open(self.memory_path, "w", encoding="utf-8") as f:
                    json.dump(self._default_data(), f, indent=2)
        except Exception as e:
            log_error(f"Failed to create goal memory file: {e}")

    def _read(self):
        try:
            with open(self.memory_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict):
                raise ValueError

            if not isinstance(data.get("goals"), list):
                raise ValueError

            if not isinstance(data.get("meta"), dict):
                data["meta"] = self._default_data()["meta"]

            return data

        except Exception as e:
            log_error(f"Failed to read goal memory: {e}")

            log_error("Recovering goal memory without overwrite")

            return copy.deepcopy(self._default_data())

    def _safe_write(self, data):
        try:
            dir_name = os.path.dirname(self.memory_path)

            if not isinstance(data.get("meta"), dict):
                data["meta"] = self._default_data()["meta"]

            data["meta"]["last_updated"] = datetime.utcnow().isoformat()

            temp_name = None
            try:
                with tempfile.NamedTemporaryFile("w", delete=False, dir=dir_name, encoding="utf-8") as tmp:
                    json.dump(data, tmp, indent=2)
                    temp_name = tmp.name

                os.replace(temp_name, self.memory_path)

            except Exception:
                if temp_name and os.path.exists(temp_name):
                    try:
                        os.remove(temp_name)
                    except Exception:
                        pass
                raise

        except Exception as e:
            log_error(f"Failed to write goal memory: {e}")

    # ---------------------------
    # Public APIs
    # ---------------------------

    def get_all_goals(self):
        with _MEMORY_LOCK:
            data = self._read()
            return [copy.deepcopy(g) for g in data.get("goals", [])]

    def get_goal(self, goal_id):
        if not goal_id:
            return None

        with _MEMORY_LOCK:
            data = self._read()
            for goal in data.get("goals", []):
                if goal.get("id") == goal_id:
                    return copy.deepcopy(goal)
        return None

    def add_goal(self, title):
        if not isinstance(title, str) or not title.strip():
            log_error("Invalid goal title")
            return None

        title = title.strip()

        with _MEMORY_LOCK:
            data = self._read()

            # deduplicate by title
            for g in data["goals"]:
                if str(g.get("title", "")).strip().lower() == title.lower():
                    return copy.deepcopy(g)

            now = datetime.utcnow().isoformat()

            new_goal = {
                "id": str(uuid.uuid4()),
                "title": title,
                "status": "pending",
                "progress": 0.0,
                "created_at": now,
                "updated_at": now,
                "dependencies": [],
                "tasks": [],
                "feedback": []
            }

            data["goals"].append(new_goal)
            self._safe_write(data)

            log_info(f"Goal added: {title}")
            return copy.deepcopy(new_goal)

    def update_goal(self, goal_id, updates: dict):
        if not goal_id or not isinstance(updates, dict):
            return None

        with _MEMORY_LOCK:
            data = self._read()

            for goal in data.get("goals", []):
                if goal.get("id") == goal_id:
                    # prevent critical field overwrite
                    safe_updates = {
                        k: v for k, v in updates.items()
                        if k not in ("id", "created_at")
                    }

                    goal.update(safe_updates)
                    goal["updated_at"] = datetime.utcnow().isoformat()
                    self._safe_write(data)
                    return copy.deepcopy(goal)

        log_error(f"Goal not found for update: {goal_id}")
        return None

    def update_status(self, goal_id, status):
        return self.update_goal(goal_id, {"status": status})

    def update_progress(self, goal_id, progress):
        try:
            progress = float(progress)
        except (TypeError, ValueError):
            log_error(f"Invalid progress value: {progress}")
            return None

        # clamp safely
        progress = max(0.0, min(100.0, progress))

        return self.update_goal(goal_id, {"progress": progress})

    def add_task(self, goal_id, task):
        if not goal_id or not task:
            return None

        with _MEMORY_LOCK:
            data = self._read()

            for goal in data.get("goals", []):
                if goal.get("id") == goal_id:
                    tasks = goal.setdefault("tasks", [])

                    # prevent duplicate tasks
                    if task not in tasks:
                        tasks.append(task)

                    goal["updated_at"] = datetime.utcnow().isoformat()
                    self._safe_write(data)
                    return copy.deepcopy(goal)

        log_error(f"Goal not found for adding task: {goal_id}")
        return None

    def add_feedback(self, goal_id, feedback):
        if not goal_id or not feedback:
            return None

        with _MEMORY_LOCK:
            data = self._read()

            for goal in data.get("goals", []):
                if goal.get("id") == goal_id:
                    goal.setdefault("feedback", []).append({
                        "message": str(feedback),
                        "timestamp": datetime.utcnow().isoformat()
                    })

                    goal["updated_at"] = datetime.utcnow().isoformat()
                    self._safe_write(data)
                    return copy.deepcopy(goal)

        log_error(f"Goal not found for feedback: {goal_id}")
        return None

    def get_pending_goals(self):
        return [
            g for g in self.get_all_goals()
            if g.get("status") in ("pending", "running")
        ]
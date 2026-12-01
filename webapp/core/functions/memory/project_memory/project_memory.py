import os
import json
from datetime import datetime

from core.functions.logging.logger import log_info, log_error


class ProjectMemory:

    def __init__(self, project_root):
        if not project_root or not isinstance(project_root, str):
            raise ValueError("Invalid project_root")

        os.makedirs(project_root, exist_ok=True)

        self.project_root = project_root
        self.memory_file = os.path.join(project_root, ".project_memory.json")

        if not os.path.exists(self.memory_file):
            self._initialize_memory()

    def _initialize_memory(self):
        try:
            os.makedirs(os.path.dirname(self.memory_file), exist_ok=True)

            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump({"files": [], "plans": [], "build_results": []}, f, indent=4)

            log_info(f"Memory initialized at {self.memory_file}")

        except Exception as e:
            log_error(f"Memory init failed → {e}")

    def _load(self):
        try:
            with open(self.memory_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict):
                raise ValueError("Invalid memory format")

            if "plans" not in data or not isinstance(data["plans"], list):
                data["plans"] = []

            if "build_results" not in data or not isinstance(data["build_results"], list):
                data["build_results"] = []

            return data

        except Exception as e:
            log_error(f"Memory load failed → {e}")
            return {"files": [], "plans": [], "build_results": []}

    def _save(self, data):
        try:
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            log_error(f"Memory save failed → {e}")

    def add_file(self, file_path, code, summary):
        data = self._load()

        if "files" not in data or not isinstance(data["files"], list):
            data["files"] = []

        # remove existing entry for same file
        data["files"] = [f for f in data["files"] if f.get("file_path") != file_path]

        data["files"].append({
            "file_path": file_path,
            "summary": summary,
            "code": code,
            "timestamp": datetime.utcnow().isoformat()
        })

        # limit memory size (keep last 200 entries)
        if len(data["files"]) > 200:
            data["files"] = data["files"][-200:]

        self._save(data)
        log_info(f"Memory updated → {file_path}")

    def get_context(self, max_files=10):
        data = self._load()

        files = data.get("files", [])

        recent_files = files[-max_files:]

        context = []
        for f in recent_files:
            file_path = f.get("file_path", "unknown")
            summary = f.get("summary", "")

            context.append(f"{file_path} → {summary}")

        return "\n".join(context)
    
    def add_plan(self, plan: dict):
        """
        Stores planner output (plan-level memory)
        """

        if not isinstance(plan, dict):
            return

        data = self._load()

        if "plans" not in data or not isinstance(data["plans"], list):
            data["plans"] = []

        data["plans"].append({
            "plan": plan,
            "timestamp": datetime.utcnow().isoformat()
        })

        # limit memory size
        if len(data["plans"]) > 100:
            data["plans"] = data["plans"][-100:]

        self._save(data)
        log_info("Plan stored in memory")

    def add_build_result(self, build_result: dict):
        if not isinstance(build_result, dict):
            return

        data = self._load()

        if "build_results" not in data or not isinstance(data["build_results"], list):
            data["build_results"] = []

        data["build_results"].append({
            "result": build_result,
            "timestamp": datetime.utcnow().isoformat()
        })

        if len(data["build_results"]) > 100:
            data["build_results"] = data["build_results"][-100:]

        self._save(data)
        log_info("Build result stored in memory")

    def get_last_build_result(self):
        data = self._load()
        build_results = data.get("build_results", [])

        if not isinstance(build_results, list) or not build_results:
            return None

        latest = build_results[-1]
        if isinstance(latest, dict):
            result = latest.get("result")
            return result if isinstance(result, dict) else latest

        return None

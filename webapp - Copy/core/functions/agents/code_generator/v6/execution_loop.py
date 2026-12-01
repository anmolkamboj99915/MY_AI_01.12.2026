from core.functions.logging.logger import log_info, log_error
import time


class ExecutionLoop:
    """
    Stage-6 Execution Loop

    Purpose:
    - Execute tasks from TaskPlanner
    - Call CodeGenerator
    - Handle retries
    - Return structured result for Evolution

    DOES NOT:
    - make decisions (DecisionEngine does)
    """

    def __init__(self, generator=None, max_retries=2):
        self.generator = generator
        self.max_retries = max(int(max_retries), 1)

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_str(self, value):
        try:
            return str(value or "").strip()
        except Exception:
            return ""

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def run(self, task):
        """
        Executes a single task
        """

        try:
            task = self._safe_dict(task)

            task_type = self._safe_str(task.get("type"))

            if task_type == "generate_file":
                return self._run_generate(task)

            if task_type == "refactor_project":
                return self._run_refactor(task)

            log_error(f"[EXECUTION] Unknown task type → {task_type}")
            return {
                "type": "unknown",
                "file_path": "",
                "code": "",
                "prompt": "",
                "context": {},
                "feedback": {"issues": [f"unknown task type: {task_type}"]},
                "success": False
            }

        except Exception as e:
            log_error(f"[EXECUTION] Run failed → {e}")
            return {
                "type": "execution_error",
                "file_path": "",
                "code": "",
                "prompt": "",
                "context": {},
                "feedback": {"issues": [str(e)]},
                "success": False
            }

    # ---------------------------
    # GENERATE FILE
    # ---------------------------

    def _run_generate(self, task):
        if not self.generator:
            log_error("[EXECUTION] Generator missing")
            return {
                "type": "generate_file",
                "file_path": "",
                "project": {},
                "code": "",
                "prompt": "",
                "context": {},
                "feedback": {"issues": ["generator missing"]},
                "success": False
            }

        file_path = self._safe_str(task.get("file_path"))
        project = self._safe_dict(task.get("project"))
        context = dict(self._safe_dict(task.get("context")))

        project_name = self._safe_str(project.get("project_name"))
        project_root = project.get("project_root")
        if not isinstance(project_root, str):
            project_root = None

        if not file_path:
            log_error("[EXECUTION] Missing file_path")
            return {
                "type": "generate_file",
                "file_path": "",
                "project": project,
                "code": "",
                "prompt": "",
                "context": context,
                "feedback": {"issues": ["missing file_path"]},
                "success": False
            }

        prompt = f"Generate file: {file_path} for project {project_name}"

        last_error = None

        for attempt in range(self.max_retries):
            try:
                log_info(f"[EXECUTION] Generating → {file_path} (attempt {attempt+1})")

                if not hasattr(self.generator, "generate_code"):
                    raise AttributeError("Generator missing generate_code()")

                code = self.generator.generate_code(
                    file_path=file_path,
                    project_prompt=prompt,
                    project_context=context,
                    project_root=project_root,
                    plan=project
                )

                if not code:
                    raise ValueError("Empty generation")

                return {
                    "type": "generate_file",
                    "file_path": file_path,
                    "project": project,
                    "code": code,
                    "prompt": prompt,
                    "context": context,
                    "feedback": {},
                    "success": True
                }

            except Exception as e:
                last_error = e
                log_error(f"[EXECUTION] Attempt failed → {e}")
                time.sleep(1)

        log_error(f"[EXECUTION] Final failure → {file_path} → {last_error}")

        return {
            "type": "generate_file",
            "file_path": file_path,
            "project": project,
            "code": "",
            "prompt": prompt,
            "context": context,
            "feedback": {
                "issues": [str(last_error)]
            },
            "success": False
        }

    # ---------------------------
    # REFACTOR TASK
    # ---------------------------

    def _run_refactor(self, task):
        try:
            project = self._safe_dict(task.get("project"))
            if not project:
                log_error("[EXECUTION] Missing project data")
                return {
                    "type": "refactor_project",
                    "file_path": "",
                    "project": {},
                    "code": "",
                    "prompt": "",
                    "context": {},
                    "feedback": {"issues": ["missing project data"]},
                    "success": False
                }

            log_info(f"[EXECUTION] Refactor triggered → {project.get('project_name')}")

            return {
                "type": "refactor_project",
                "file_path": "",
                "project": project,
                "code": "",
                "prompt": "",
                "context": {},
                "feedback": {
                    "improvements": ["refactor suggested"]
                },
                "success": True
            }

        except Exception as e:
            log_error(f"[EXECUTION] Refactor failed → {e}")
            return {
                "type": "refactor_project",
                "file_path": "",
                "project": {},
                "code": "",
                "prompt": "",
                "context": {},
                "feedback": {"issues": [str(e)]},
                "success": False
            }
        
        
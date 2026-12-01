import os
import re
from core.functions.logging.logger import logger


class DependencyManager:

    def __init__(self):
        self.dependencies = set()

    # ---------------- EXTRACT IMPORTS ----------------
    def extract_from_code(self, code):
        try:
            if not code or not isinstance(code, str):
                return

            # import x, y
            import_matches = re.findall(
                r'^\s*import\s+([a-zA-Z0-9_,\s\.]+)',
                code,
                re.MULTILINE
            )

            for match in import_matches:
                parts = match.split(",")
                for part in parts:
                    base = part.strip().split(".")[0]
                    if base:
                        self.dependencies.add(base)

            # from x import y
            from_matches = re.findall(
                r'^\s*from\s+([a-zA-Z_][a-zA-Z0-9_\.]*)\s+import',
                code,
                re.MULTILINE
            )

            for imp in from_matches:
                base = imp.split(".")[0]
                if base:
                    self.dependencies.add(base)

        except Exception as e:
            logger.error(f"[Dependency] Extraction failed → {e}")

    # ---------------- SCAN PROJECT ----------------
    def scan_project(self, project_path):

        if not project_path or not os.path.exists(project_path):
            logger.error(f"[Dependency] Invalid project path → {project_path}")
            return

        for root, _, files in os.walk(project_path):
            for file in files:
                if file.endswith(".py"):
                    path = os.path.join(root, file)

                    try:
                        with open(path, "r", encoding="utf-8") as f:
                            code = f.read()
                            self.extract_from_code(code)

                    except Exception as e:
                        logger.error(f"[Dependency] File read failed → {path} → {e}")

    # ---------------- FILTER BUILTINS ----------------
    def filter_dependencies(self):

        builtin_ignore = {
            "os", "sys", "re", "json", "time", "math", "random",
            "datetime", "typing", "subprocess", "pathlib",
            "logging", "collections", "itertools", "functools",
            "threading", "uuid"
        }

        self.dependencies = {
            dep for dep in self.dependencies
            if dep not in builtin_ignore
        }

    # ---------------- GENERATE REQUIREMENTS ----------------
    def generate_requirements(self, project_path):

        try:
            if not project_path or not os.path.exists(project_path):
                logger.error(f"[Dependency] Invalid path for requirements → {project_path}")
                return

            self.filter_dependencies()

            if not self.dependencies:
                logger.info("[Dependency] No external dependencies found")
                return

            req_path = os.path.join(project_path, "requirements.txt")

            os.makedirs(project_path, exist_ok=True)

            with open(req_path, "w", encoding="utf-8") as f:
                for dep in sorted(self.dependencies):
                    f.write(dep + "\n")

            logger.info("[Dependency] requirements.txt generated")

        except Exception as e:
            logger.error(f"[Dependency] requirements generation failed → {e}")

    # ---------------- MAIN ENTRY ----------------
    def process(self, project_path):
        if not project_path or not isinstance(project_path, str):
            logger.error(f"[Dependency] Invalid project_path → {project_path}")
            return

        self.dependencies = set()
        self.scan_project(project_path)
        self.generate_requirements(project_path)
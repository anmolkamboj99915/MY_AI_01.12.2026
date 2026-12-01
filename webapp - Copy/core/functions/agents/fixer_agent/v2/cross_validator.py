import os
import subprocess


class CrossValidator:
    """
    Validates the WHOLE project after fixes.

    Purpose:
    - detect project-level breakage
    - catch cross-file issues missed by per-file validation
    - ensure system integrity

    Strategy:
    1. try pytest
    2. fallback to compileall
    3. lightweight import scan (last fallback)
    """

    TIMEOUT = 15
    MAX_OUTPUT = 3000

    def validate(self, project_path):
        """
        :param project_path: root of project
        :return: dict {success: bool, reason: str, output: str}
        """

        if not project_path or not isinstance(project_path, str):
            return {
                "success": False,
                "reason": "invalid_project_path",
                "output": ""
            }

        # --- 1. Try pytest ---
        try:
            result = subprocess.run(
                ["python", "-m", "pytest"],
                cwd=project_path,
                capture_output=True,
                timeout=self.TIMEOUT
            )

            if result.returncode == 0:
                return {
                    "success": True,
                    "reason": "pytest_passed",
                    "output": result.stdout.decode(errors="ignore")[:self.MAX_OUTPUT]
                }

            return {
                "success": False,
                "reason": "pytest_failed",
                "output": result.stderr.decode(errors="ignore")[:self.MAX_OUTPUT]
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "reason": "pytest_timeout",
                "output": ""
            }
        except Exception:
            pass

        # --- 2. Fallback: compile all python files ---
        try:
            result = subprocess.run(
                ["python", "-m", "compileall", "."],
                cwd=project_path,
                capture_output=True,
                timeout=self.TIMEOUT
            )

            if result.returncode == 0:
                return {
                    "success": True,
                    "reason": "compileall_passed",
                    "output": result.stdout.decode(errors="ignore")[:self.MAX_OUTPUT]
                }

            return {
                "success": False,
                "reason": "compile_failed",
                "output": result.stderr.decode(errors="ignore")[:self.MAX_OUTPUT]
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "reason": "compile_timeout",
                "output": ""
            }
        except Exception:
            pass

        # --- 3. Last fallback: basic import validation ---
        try:
            errors = []

            for root, _, files in os.walk(project_path):
                for f in files:
                    if not f.endswith(".py"):
                        continue

                    full_path = os.path.join(root, f)

                    try:
                        with open(full_path, "r", encoding="utf-8", errors="ignore") as file:
                            code = file.read(200000)

                        compile(code, full_path, "exec")

                    except Exception as e:
                        errors.append(str(e))

                    if len(errors) >= 10:
                        break

            if not errors:
                return {
                    "success": True,
                    "reason": "import_check_passed",
                    "output": ""
                }

            return {
                "success": False,
                "reason": "import_errors",
                "output": "\n".join(errors[:5])
            }

        except Exception as e:
            return {
                "success": False,
                "reason": "validator_crash",
                "output": str(e)[:self.MAX_OUTPUT]
            }
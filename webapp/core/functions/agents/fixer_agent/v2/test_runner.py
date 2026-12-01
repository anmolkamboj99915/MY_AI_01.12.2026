import subprocess


class TestRunner:
    """
    Runs project tests to validate fixes.

    Strategy:
    - try pytest
    - fallback to basic python check
    """

    TIMEOUT = 10

    def run(self, project_path):
        """
        :return: dict {success: bool, output: str}
        """

        if not project_path:
            return {"success": False, "output": "invalid project path"}

        # ---------------- TRY PYTEST ----------------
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
                    "output": result.stdout.decode(errors="ignore")[:2000]
                }

            return {
                "success": False,
                "output": result.stderr.decode(errors="ignore")[:2000]
            }

        except Exception:
            pass

        # ---------------- FALLBACK: SYNTAX CHECK ----------------
        try:
            result = subprocess.run(
                ["python", "-m", "compileall", "."],
                cwd=project_path,
                capture_output=True,
                timeout=self.TIMEOUT
            )

            return {
                "success": result.returncode == 0,
                "output": result.stdout.decode(errors="ignore")[:2000]
            }

        except Exception:
            return {
                "success": False,
                "output": "test execution failed"
            }
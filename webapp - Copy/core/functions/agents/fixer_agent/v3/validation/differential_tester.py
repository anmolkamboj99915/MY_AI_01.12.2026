class DifferentialTester:
    """
    Compares behavior before vs after fix.
    """

    TIMEOUT = 5

    def compare(self, before_code, after_code, sandbox):
        if not isinstance(before_code, str) or not isinstance(after_code, str):
            return {
                "consistent": False,
                "reason": "invalid_input"
            }

        # 🔥 FIX 3: sandbox validation
        if not sandbox or not hasattr(sandbox, "run_code"):
            return {
                "consistent": False,
                "reason": "invalid_sandbox"
            }

        try:
            before_result = sandbox.run_code(before_code)
            after_result = sandbox.run_code(after_code)

            if not isinstance(before_result, dict) or not isinstance(after_result, dict):
                return {
                    "consistent": False,
                    "reason": "invalid_sandbox_output"
                }

            before_success = before_result.get("success")
            after_success = after_result.get("success")

            before_rc = before_result.get("returncode")
            after_rc = after_result.get("returncode")

            # normalize success
            if not isinstance(before_success, bool):
                before_success = (before_rc == 0)
            elif before_rc not in (0, None):
                before_success = False

            if not isinstance(after_success, bool):
                after_success = (after_rc == 0)
            elif after_rc not in (0, None):
                after_success = False

            before_out = self._normalize(before_result)
            after_out = self._normalize(after_result)

            # 🔥 FIX 1: regression detection (MOST IMPORTANT)
            if before_success and not after_success:
                return {
                    "consistent": False,
                    "before_output": before_out,
                    "after_output": after_out,
                    "reason": "regression_detected"
                }

            # 🔹 improvement case
            if not before_success and after_success:
                return {
                    "consistent": True,
                    "before_output": before_out,
                    "after_output": after_out,
                    "reason": "improved_behavior"
                }

            # 🔹 same behavior
            if before_out == after_out:
                return {
                    "consistent": True,
                    "before_output": before_out,
                    "after_output": after_out
                }

            return {
                "consistent": False,
                "before_output": before_out,
                "after_output": after_out,
                "reason": "behavior_changed"
            }

        except Exception as e:
            return {
                "consistent": False,
                "reason": str(e)[:200]
            }

    def _normalize(self, result):
        """
        Normalize sandbox output for comparison
        """
        try:
            if not isinstance(result, dict):
                return ""

            stdout = str(result.get("stdout", "") or "")
            stderr = str(result.get("stderr", "") or "")
            returncode = result.get("returncode")

            # 🔥 FIX 2: stronger normalization
            def clean(text):
                return " ".join(text.strip().split())

            stdout = clean(stdout)
            stderr = clean(stderr)

            # 🔒 prioritize stdout (actual behavior)
            return f"{stdout}|{returncode}|{stderr}"

        except Exception:
            return ""
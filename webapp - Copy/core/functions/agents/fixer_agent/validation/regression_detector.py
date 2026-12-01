class RegressionDetector:
    """
    Detects regressions introduced by fixes.
    """

    def detect(self, before_result, after_result):
        try:
            if not isinstance(before_result, dict) or not isinstance(after_result, dict):
                return {
                    "regression": False,
                    "reason": "invalid_input"
                }

            before_success = bool(before_result.get("success", False))
            after_success = bool(after_result.get("success", False))

            before_error = self._extract_error(before_result)
            after_error = self._extract_error(after_result)

            # 🔹 Case 1: previously working → now broken
            if before_success and not after_success:
                return {
                    "regression": True,
                    "reason": "success_to_failure"
                }

            # 🔹 Case 2: error worsened (combined logic)
            if before_error and after_error and before_error != after_error:

                # keyword escalation
                severe_tokens = ["traceback", "exception", "fatal"]
                escalation = (
                    any(x in after_error for x in severe_tokens) and
                    not any(x in before_error for x in severe_tokens)
                )

                # length-based worsening (restored)
                length_worse = len(after_error) > len(before_error) * 1.2

                if escalation or length_worse:
                    return {
                        "regression": True,
                        "reason": "error_worsened"
                    }

                # 🔒 generic mismatch fallback (new safety)
                return {
                    "regression": True,
                    "reason": "error_changed"
                }

            # 🔹 Case 3: new error introduced
            if not before_error and after_error:
                return {
                    "regression": True,
                    "reason": "new_error"
                }

            # 🔹 Case 4: behavior divergence (normalized)
            before_sig = self._signature(before_result)
            after_sig = self._signature(after_result)

            if before_success and after_success:
                if before_sig and after_sig and before_sig != after_sig:
                    # ignore tiny differences
                    if abs(len(before_sig) - len(after_sig)) > 20:
                        return {
                            "regression": True,
                            "reason": "behavior_changed"
                        }

            return {
                "regression": False,
                "reason": None
            }

        except Exception as e:
            return {
                "regression": False,
                "reason": str(e)[:200]
            }

    def _extract_error(self, result):
        try:
            if not isinstance(result, dict):
                return ""

            stderr = result.get("stderr") or ""
            return str(stderr).strip().lower()

        except Exception:
            return ""

    def _signature(self, result):
        try:
            if not isinstance(result, dict):
                return ""

            stdout = " ".join(str(result.get("stdout", "")).split())
            stderr = " ".join(str(result.get("stderr", "")).split())
            returncode = result.get("returncode")

            return f"{stdout}|{stderr}|{returncode}"

        except Exception:
            return ""
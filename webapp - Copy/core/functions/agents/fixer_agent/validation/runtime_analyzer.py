class RuntimeAnalyzer:
    """
    Analyzes runtime execution results.

    Purpose:
    - extract signals from sandbox/test execution
    - detect patterns (exceptions, timeouts, crashes)
    - support validation + decision layers

    NOTE:
    - lightweight heuristic-based
    """

    def analyze(self, result):
        try:
            if not isinstance(result, dict):
                return self._default()

            returncode = result.get("returncode")

            # normalize returncode
            try:
                returncode = int(returncode) if returncode is not None else None
            except Exception:
                returncode = None

            success = result.get("success")

            stdout = str(result.get("stdout", "") or "")
            stderr = str(result.get("stderr", "") or "")
            stderr_lower = stderr.lower()

            # 🔒 balanced success derivation
            if not isinstance(success, bool):
                success = (returncode == 0 and "traceback" not in stderr_lower)
            else:
                if returncode not in (0, None):
                    success = False
                # only downgrade if traceback AND failure context
                elif "traceback" in stderr_lower and not success:
                    success = False

            error_type = self._classify(stderr, returncode)

            # 🔒 precise signal detection (no false positives)
            signals = {
                "has_output": bool(stdout.strip()),
                "has_error": bool(stderr.strip()),
                "timeout": any(x in stderr_lower for x in ["timeout", "timed out", "killed", "terminated"]),
                "exception": any(x in stderr_lower for x in [
                    "exception", "traceback", "assertionerror", "runtimeerror"
                ]),
                "traceback": "traceback" in stderr_lower
            }

            return {
                "success": success,
                "error_type": error_type,
                "signals": signals
            }

        except Exception:
            return self._default()

    def _classify(self, stderr, returncode):
        try:
            s = (stderr or "").lower()

            if "timeout" in s:
                return "timeout"

            if "syntaxerror" in s:
                return "syntax_error"

            if "typeerror" in s:
                return "type_error"

            if "nameerror" in s:
                return "undefined_symbol"

            if "importerror" in s or "modulenotfounderror" in s:
                return "missing_dependency"

            if "attributeerror" in s:
                return "attribute_error"

            if "valueerror" in s:
                return "value_error"

            if "keyerror" in s:
                return "key_error"

            if "indexerror" in s:
                return "index_error"

            if "zerodivisionerror" in s:
                return "zero_division"

            if (
                "exception" in s
                or "traceback" in s
                or "assertionerror" in s
                or "runtimeerror" in s
                or "oserror" in s
            ):
                return "runtime_exception"

            if returncode not in (0, None):
                return "runtime_failure"

            return "ok"

        except Exception:
            return "unknown"

    def _default(self):
        return {
            "success": False,
            "error_type": "unknown",
            "signals": {}
        }
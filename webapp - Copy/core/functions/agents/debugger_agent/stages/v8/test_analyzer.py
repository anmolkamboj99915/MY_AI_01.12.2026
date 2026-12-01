import re
from core.functions.logging.logger import log_error


class TestAnalyzer:
    """
    Stage-8: Test Failure Analyzer

    Converts raw test output → structured failures
    """

    def analyze(self, test_output):
        results = []

        if not isinstance(test_output, str) or not test_output.strip():
            return results

        try:
            lines = test_output.splitlines()

            current_test = None
            current_file = None
            current_line = None

            for line in lines:
                line = line.strip()

                # ---- Detect test name ----
                match_test = re.search(r"(test_[a-zA-Z0-9_]+)", line)
                if match_test:
                    current_test = match_test.group(1)

                # ---- Detect file + line (support both quote styles) ----
                match_file = re.search(r'File ["\'](.+?)["\'], line (\d+)', line)
                if match_file:
                    current_file = match_file.group(1).replace("\\", "/")
                    current_line = int(match_file.group(2))

                # ---- Detect assertion / failure ----
                if any(k in line.lower() for k in ["assert", "error", "failed"]):
                    failure_msg = line

                    results.append({
                        "test": current_test,
                        "file": current_file,
                        "line": current_line,
                        "failure": failure_msg
                    })

                    # reset for next block
                    current_test = None
                    current_file = None
                    current_line = None

        except Exception as e:
            log_error(f"[TEST_ANALYZER] Failed → {e}")

        return results
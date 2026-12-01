import subprocess
import tempfile
import os
import sys

from core.logger import log_error


def run_lint(code: str) -> list:
    """
    PURPOSE:
    - Run linting using pyflakes
    - Return list of issues (strings)
    """

    if not code or not code.strip():
        return []

    issues = []
    temp_path = None

    try:
        # ------------------ CREATE TEMP FILE ------------------ #
        with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as f:
            f.write(code)
            f.flush()  # ✅ ensure content written
            temp_path = f.name

        # ------------------ RUN PYFLAKES ------------------ #
        result = subprocess.run(
            [sys.executable, "-m", "pyflakes", temp_path],
            capture_output=True,
            text=True,
            timeout=5
        )

        # ✅ combine outputs safely without duplication
        raw_output = (result.stderr or "") + ("\n" + result.stdout if result.stdout else "")

        if raw_output:
            lines = raw_output.strip().splitlines()

            # ✅ deduplicate while preserving order
            unique_lines = list(dict.fromkeys(lines))

            issues.extend(unique_lines)

    except FileNotFoundError:
        log_error("[LINT] pyflakes not installed")
    except subprocess.TimeoutExpired:
        log_error("[LINT] Timeout during linting")
    except Exception as e:
        log_error(f"[LINT] Failed: {e}")

    finally:
        try:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass

    return issues
import subprocess
import tempfile
import os
import ast
import sys

from core.logger import log_error


def run_type_check(code: str) -> list:
    """
    PURPOSE:
    - Run type checking using mypy
    - ALSO detect syntax errors (important)
    """

    if not code or not code.strip():
        return []

    issues = []
    temp_path = None

    # ------------------ SYNTAX CHECK ------------------ #
    has_syntax_error = False
    try:
        ast.parse(code)
    except SyntaxError as e:
        issues.append(f"SyntaxError: {e}")
        has_syntax_error = True

    if has_syntax_error:
        return issues

    try:
        # ------------------ CREATE TEMP FILE ------------------ #
        with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as f:
            f.write(code)
            f.flush()  # ✅ ensure write
            temp_path = f.name

        # ------------------ RUN MYPY ------------------ #
        result = subprocess.run(
            [sys.executable, "-m", "mypy", "--ignore-missing-imports", temp_path],
            capture_output=True,
            text=True,
            timeout=8
        )

        # ✅ combine + deduplicate
        raw_output = (result.stdout or "") + ("\n" + result.stderr if result.stderr else "")

        if raw_output:
            lines = list(dict.fromkeys(raw_output.strip().splitlines()))

            for line in lines:
                if any(k in line for k in (": error:", ": note:", ": warning:")):
                    issues.append(line.strip())

    except FileNotFoundError:
        log_error("[TYPE] mypy not installed")
    except subprocess.TimeoutExpired:
        log_error("[TYPE] Timeout during type checking")
    except Exception as e:
        log_error(f"[TYPE] Failed: {e}")

    finally:
        try:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass

    return issues
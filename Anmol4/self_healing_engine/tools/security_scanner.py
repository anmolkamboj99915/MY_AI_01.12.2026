import subprocess
import tempfile
import os
import sys

from core.logger import log_error


def run_security(code: str) -> list:
    """
    PURPOSE:
    - Run security scan using bandit
    - Detect risky patterns in code
    """

    if not code or not code.strip():
        return []

    issues = []
    temp_path = None

    try:
        # ------------------ CREATE TEMP FILE ------------------ #
        with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as f:
            f.write(code)
            f.flush()
            temp_path = f.name

        # ------------------ RUN BANDIT ------------------ #
        result = subprocess.run(
            [sys.executable, "-m", "bandit", "-q", temp_path],
            capture_output=True,
            text=True,
            timeout=8
        )

        # ✅ combine outputs safely
        raw_output = (result.stdout or "") + ("\n" + result.stderr if result.stderr else "")

        if raw_output:
            lines = list(dict.fromkeys(raw_output.strip().splitlines()))

            # ✅ group structured issues
            current = []

            for line in lines:
                if "Issue:" in line and current:
                    issues.append(" | ".join(current))
                    current = []

                if any(k in line for k in ("Issue:", "Severity:", "Confidence:", "Location:")):
                    current.append(line.strip())

            if current:
                issues.append(" | ".join(current))

    except FileNotFoundError:
        log_error("[SECURITY] bandit not installed")
    except subprocess.TimeoutExpired:
        log_error("[SECURITY] Timeout during scan")
    except Exception as e:
        log_error(f"[SECURITY] Failed: {e}")

    finally:
        try:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass

    return issues
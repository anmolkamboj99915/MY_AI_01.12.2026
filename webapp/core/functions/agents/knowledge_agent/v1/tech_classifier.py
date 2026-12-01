import re
from core.functions.logging.logger import log_info


class TechClassifier:
    """
    Stage 6 — Smart Tech Detection (rule-based, upgrade-ready)

    Features:
    - multi-label detection
    - clean separation of technologies
    - avoids incorrect mappings (e.g. flask ≠ python)
    - word-boundary safe matching
    """

    TECH_PATTERNS = {
        "python": [
            r"\bpython\b",
        ],
        "django": [
            r"\bdjango\b",
        ],
        "flask": [
            r"\bflask\b",
        ],
        "javascript": [
            r"\bjavascript\b",
            r"\bjs\b",
        ],
        "node": [
            r"\bnodejs\b",
        ],
        "react": [
            r"\breact\b",
        ],
        "html": [
            r"\bhtml\b",
        ],
        "css": [
            r"\bcss\b",
        ],
        "sql": [
            r"\bsql\b",
            r"\bmysql\b",
            r"\bpostgres\b",
        ],
        "api": [
            r"\bapi\b",
            r"\brest\b",
        ],
    }

    def run(self, prompt):
        if not isinstance(prompt, str):
            prompt = str(prompt or "")

        text = prompt.lower()
        detected = set()

        for tech, patterns in self.TECH_PATTERNS.items():
            for pattern in patterns:
                try:
                    if re.search(pattern, text):
                        detected.add(tech)
                        break
                except Exception:
                    continue

        result = sorted(detected)

        try:
            log_info(f"[TECH_CLASSIFIER] → {result}")
        except Exception:
            pass

        return result
    
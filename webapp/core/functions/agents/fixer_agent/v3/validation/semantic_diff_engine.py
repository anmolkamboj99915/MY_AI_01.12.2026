from collections import Counter
import re


class SemanticDiffEngine:
    """
    Detects semantic (meaning-level) changes between code versions.
    """

    MAX_SCAN_LINES = 2000

    def analyze(self, before, after):
        try:
            if not isinstance(before, str):
                before = str(before or "")
            if not isinstance(after, str):
                after = str(after or "")

            if before == after:
                return {
                    "changed": False,
                    "impact": "none",
                    "signals": {}
                }

            before_lines = [l.strip() for l in before.splitlines()[:self.MAX_SCAN_LINES] if l.strip()]
            after_lines = [l.strip() for l in after.splitlines()[:self.MAX_SCAN_LINES] if l.strip()]

            before_counter = Counter(before_lines)
            after_counter = Counter(after_lines)

            added = []
            removed = []

            for line, count in after_counter.items():
                diff = count - before_counter.get(line, 0)
                if diff > 0:
                    added.extend([line] * diff)

            for line, count in before_counter.items():
                diff = count - after_counter.get(line, 0)
                if diff > 0:
                    removed.extend([line] * diff)

            signals = {
                "added_lines": len(added),
                "removed_lines": len(removed),
                "control_flow_change": self._detect_control_flow(added, removed),
                "structure_change": self._detect_structure(added, removed),
                "import_change": self._detect_imports(added, removed)
            }

            impact = self._classify_impact(signals)

            return {
                "changed": True,
                "impact": impact,
                "signals": signals
            }

        except Exception:
            return {
                "changed": False,
                "impact": "unknown",
                "signals": {}
            }

    def _tokenize(self, line):
        # 🔒 robust tokenization
        return re.sub(r"[^\w]+", " ", line.lower()).split()

    def _detect_control_flow(self, added, removed):
        keywords = {
            "if", "elif", "else",
            "for", "while",
            "try", "except", "finally",
            "return", "break", "continue",
            "raise", "with"
        }

        try:
            for line in list(added) + list(removed):
                tokens = self._tokenize(line)

                if any(tok in keywords for tok in tokens):
                    return True

            return False
        except Exception:
            return False

    def _detect_structure(self, added, removed):
        try:
            for line in list(added) + list(removed):
                l = line.strip().lower()
                if l.startswith("def ") or l.startswith("class "):
                    return True
            return False
        except Exception:
            return False

    def _detect_imports(self, added, removed):
        try:
            for line in list(added) + list(removed):
                l = line.strip().lower()
                if l.startswith("import ") or l.startswith("from "):
                    return True
            return False
        except Exception:
            return False

    def _classify_impact(self, signals):
        try:
            score = 0

            if signals.get("control_flow_change"):
                score += 3

            if signals.get("structure_change"):
                score += 3

            if signals.get("import_change"):
                score += 2

            change_volume = signals.get("added_lines", 0) + signals.get("removed_lines", 0)

            if change_volume > 30:
                score += 2
            elif change_volume > 10:
                score += 1

            if score >= 5:
                return "high"
            elif score >= 3:
                return "medium"
            else:
                return "low"

        except Exception:
            return "unknown"
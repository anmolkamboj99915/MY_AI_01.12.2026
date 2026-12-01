class ImpactAnalyzer:
    """
    Predicts potential impact of a fix BEFORE applying it.
    """

    RISK_THRESHOLD = 50

    def analyze(self, before_code, after_code):
        if not isinstance(before_code, str):
            before_code = str(before_code or "")
        if not isinstance(after_code, str):
            after_code = str(after_code or "")

        try:
            risk = 0
            reasons = []

            # 🔹 Large change detection
            size_diff = abs(len(after_code) - len(before_code))
            base_len = max(len(before_code), 1)

            if base_len > 100 and size_diff > base_len * 0.5:
                risk += 30
                reasons.append("large_change")

            # 🔹 Definition diff (refined rename detection)
            before_defs = self._extract_defs(before_code)
            after_defs = self._extract_defs(after_code)

            removed_defs = before_defs - after_defs
            added_defs = after_defs - before_defs

            if removed_defs and added_defs:
                overlap = len(before_defs & after_defs)
                if overlap > 0 and len(removed_defs) == len(added_defs):
                    risk += 10
                    reasons.append("possible_rename")
                else:
                    risk += 40
                    reasons.append("removed_definitions")
            elif removed_defs:
                if len(removed_defs) == 1 and len(before_defs) > 5:
                    risk += 10
                else:
                    risk += 40
                    reasons.append("removed_definitions")

            # 🔹 Import diff (improved granularity)
            before_imports = self._normalize_imports(before_code)
            after_imports = self._normalize_imports(after_code)

            if before_imports - after_imports:
                risk += 20
                reasons.append("removed_imports")

            # 🔹 Shrink detection (combined)
            before_lines = [l.strip() for l in before_code.splitlines() if l.strip() and not l.strip().startswith("#")]
            after_lines = [l.strip() for l in after_code.splitlines() if l.strip() and not l.strip().startswith("#")]

            if before_lines:
                if len(after_lines) < len(before_lines) * 0.5:
                    risk += 40
                    reasons.append("code_shrink")

            # 🔒 restore size-based safety
            if len(after_code.strip()) < len(before_code.strip()) * 0.4:
                risk += 30
                reasons.append("code_shrink_size")

            risk = min(risk, 100)
            risk_level = self._level(risk)

            return {
                "risk_score": risk,
                "risk_level": risk_level,
                "reasons": reasons
            }

        except Exception:
            return {
                "risk_score": 0,
                "risk_level": "low",
                "reasons": []
            }

    def is_safe(self, impact_result):
        if not isinstance(impact_result, dict):
            return False
        return impact_result.get("risk_score", 0) < self.RISK_THRESHOLD

    def _level(self, score):
        if score < 20:
            return "low"
        if score < 50:
            return "medium"
        return "high"

    def _extract_defs(self, code):
        results = set()

        for line in code.splitlines():
            line = line.strip()
            if line.startswith("def "):
                name = line.split("def ")[1].split("(")[0].strip()
                results.add(name)
            elif line.startswith("class "):
                name = line.split("class ")[1].split("(")[0].replace(":", "").strip()
                results.add(name)

        return results

    def _extract_imports(self, code):
        results = set()

        for line in code.splitlines():
            line = line.strip()
            if line.startswith("import ") or line.startswith("from "):
                results.add(line)

        return results

    def _normalize_imports(self, code):
        normalized = set()

        for line in self._extract_imports(code):
            parts = line.replace(",", " ").split()

            if not parts:
                continue

            if parts[0] == "import":
                for p in parts[1:]:
                    if p != "as":
                        normalized.add(p.split(".")[0])

            elif parts[0] == "from" and len(parts) > 3:
                module = parts[1].split(".")[0]
                for p in parts[3:]:
                    if p != "as":
                        normalized.add(f"{module}.{p}")

        return normalized
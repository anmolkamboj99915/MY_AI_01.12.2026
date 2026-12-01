from core.functions.logging.logger import log_error


class MistakeEngine:
    """
    Mistake Engine for CodeGenerator
    """

    def __init__(self):
        pass

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _normalize_lower(self, items):
        return [
            str(i).lower().strip()
            for i in items
            if isinstance(i, str) and i.strip()
        ]

    def _deduplicate(self, items, key_fn):
        seen = set()
        result = []

        for item in items:
            key = key_fn(item)
            if key and key not in seen:
                seen.add(key)
                result.append(item)

        return result

    def extract_relevant_mistakes(self, mistakes, features=None):
        try:
            mistakes = self._safe_list(mistakes)

            if not mistakes:
                return []

            # ✅ FIX 1: validate features
            if not isinstance(features, (list, tuple, set)) or not features:
                result = mistakes
            else:
                features_lower = self._normalize_lower(features)

                filtered = []

                for m in mistakes:
                    if not isinstance(m, dict):
                        continue

                    text = str(m.get("error") or "").lower()

                    if any(
                        f in text or text in f
                        for f in features_lower
                    ):
                        filtered.append(m)

                result = filtered or mistakes


            # ✅ FIX 3: better dedup (error + file)
            result = self._deduplicate(
                result,
                key_fn=lambda x: (
                    str(x.get("error", "")).lower(),
                    str(x.get("file", "")).lower()
                )
            )

            return result[:5]

        except Exception as e:
            log_error(f"[MISTAKE_ENGINE] Extraction failed → {e}")
            return []

    def build_prevention(self, mistakes, file_path=None):
        try:
            if not isinstance(mistakes, list) or not mistakes:
                return ""

            lines = []

            for m in mistakes:
                if not isinstance(m, dict):
                    continue

                clean = str(m.get("error") or "").strip()
                if not clean:
                    continue

                text = clean.lower()

                if "import" in text:
                    hint = f"Ensure all required imports are included ({clean})"
                elif "async" in text or "await" in text:
                    hint = f"Use correct async/await usage ({clean})"
                elif "syntax" in text:
                    hint = f"Avoid syntax errors and validate code structure ({clean})"
                elif "undefined" in text or "not defined" in text:
                    hint = f"Avoid undefined variables or references ({clean})"
                elif "none" in text or "null" in text:
                    hint = f"Handle null/None values safely ({clean})"
                elif "type" in text:
                    hint = f"Ensure correct data types are used ({clean})"
                elif "keyerror" in text or "index" in text:
                    hint = f"Validate keys/index access before usage ({clean})"
                elif "timeout" in text or "performance" in text:
                    hint = f"Optimize performance and avoid timeouts ({clean})"
                else:
                    hint = f"Avoid: {clean}"

                lines.append(f"- {hint}")

            if not lines:
                return ""

            text = "\n".join(lines[:5])
            file_info = f"\nTarget File: {file_path}" if file_path else ""

            return f"""
ERROR PREVENTION RULES:
{text}
{file_info}
""".strip()

        except Exception as e:
            log_error(f"[MISTAKE_ENGINE] Prevention build failed → {e}")
            return ""

    def extract_risk_hints(self, mistakes):
        try:
            if not isinstance(mistakes, list) or not mistakes:
                return []

            risks = []

            for m in mistakes:
                if not isinstance(m, dict):
                    continue

                err = str(m.get("error") or "").lower()

                if "import" in err:
                    risks.append("missing imports risk")

                if "async" in err or "await" in err:
                    risks.append("async misuse risk")

                if "syntax" in err:
                    risks.append("syntax error risk")

                if "undefined" in err or "not defined" in err:
                    risks.append("undefined variable risk")

                if "timeout" in err or "performance" in err:
                    risks.append("performance/timeout risk")

                if "null" in err or "none" in err:
                    risks.append("null handling risk")

                if "type" in err:
                    risks.append("type mismatch risk")

            risks = self._deduplicate(risks, key_fn=lambda x: x.lower())

            return risks[:10]

        except Exception as e:
            log_error(f"[MISTAKE_ENGINE] Risk extraction failed → {e}")
            return []

    def build_risk_block(self, risks, file_path=None):
        try:
            if not isinstance(risks, list) or not risks:
                return ""

            clean = [
                r.strip() for r in risks
                if isinstance(r, str) and r.strip()
            ]

            if not clean:
                return ""

            text = "\n".join(f"- {r}" for r in clean[:10])
            file_info = f"\nTarget File: {file_path}" if file_path else ""

            return f"""
KNOWN RISK AREAS:
{text}
{file_info}
""".strip()

        except Exception as e:
            log_error(f"[MISTAKE_ENGINE] Risk block failed → {e}")
            return ""
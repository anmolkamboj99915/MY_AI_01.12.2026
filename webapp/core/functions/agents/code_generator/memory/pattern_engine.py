from core.functions.logging.logger import log_error


class PatternEngine:
    """
    Pattern Engine for CodeGenerator
    """

    def __init__(self):
        pass

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _normalize(self, items):
        return [
            str(i).strip()
            for i in items
            if isinstance(i, str) and i.strip()
        ]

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

    def extract_relevant_patterns(self, patterns, features=None):
        try:
            patterns = self._safe_list(patterns)

            if not patterns:
                return []

            if not isinstance(features, (list, tuple, set)) or not features:
                result = patterns
            else:
                features_lower = self._normalize_lower(features)

                filtered = []

                for p in patterns:
                    if not isinstance(p, dict):
                        continue

                    raw_features = p.get("features", [])
                    p_features = self._normalize_lower(raw_features)

                    # 🔧 fallback to content if no features
                    if not p_features:
                        content = str(p.get("content", "")).lower()
                        if any(f in content for f in features_lower):
                            filtered.append(p)
                        continue

                    if any(
                        f == pf or f in pf or pf in f
                        for f in features_lower
                        for pf in p_features
                    ):
                        filtered.append(p)

                result = filtered or patterns

            result = self._deduplicate(
                result,
                key_fn=lambda x: (
                    str(x.get("content", "")).lower(),
                    str(x.get("project_name", "")).lower(),
                    str(x.get("file", "")).lower()
                )
            )

            return result[:5]

        except Exception as e:
            log_error(f"[PATTERN_ENGINE] Extraction failed → {e}")
            return []

    def build_guidance(self, patterns, project_name=None):
        try:
            if not isinstance(patterns, list) or not patterns:
                return ""

            guidance_lines = []

            for p in patterns:
                if not isinstance(p, dict):
                    continue

                name = str(p.get("project_name") or "unknown_project").strip()

                # ✅ FIX: preserve casing
                raw_features = p.get("features", [])
                content = str(p.get("content", "")).strip()

                if isinstance(raw_features, list) and raw_features:
                    features = ", ".join(
                        str(f).strip() for f in raw_features[:5]
                        if isinstance(f, str)
                    )
                    guidance_lines.append(
                        f"- Follow pattern from '{name}' → {features}"
                    )
                elif content:
                    guidance_lines.append(
                        f"- Pattern ({name}) → {content[:120]}"
                    )

            if not guidance_lines:
                return ""

            text = "\n".join(guidance_lines[:5])
            project_info = f"\nProject: {project_name}" if project_name else ""

            return f"""
IMPLEMENTATION GUIDANCE (USE AS REFERENCE):
{text}
{project_info}
""".strip()

        except Exception as e:
            log_error(f"[PATTERN_ENGINE] Guidance build failed → {e}")
            return ""

    def extract_code_hints(self, patterns):
        try:
            if not isinstance(patterns, list) or not patterns:
                return []

            hints = []

            for p in patterns:
                if not isinstance(p, dict):
                    continue

                features = p.get("features", [])
                if not isinstance(features, list):
                    continue

                for f in features:
                    f = str(f).lower().strip()

                    # ✅ FIX: controlled keyword matching
                    if any(k in f for k in ["auth", "jwt", "login", "token", "security"]):
                        hints.append("use authentication middleware and secure token handling")

                    elif any(k in f for k in ["api", "endpoint", "route"]):
                        hints.append("use structured routing and request validation")

                    elif any(k in f for k in ["database", "db", "orm", "sql"]):
                        hints.append("use models and database abstraction layer")

                    elif any(k in f for k in ["async", "await"]):
                        hints.append("use async functions for better performance")

                    elif any(k in f for k in ["cache", "redis"]):
                        hints.append("implement caching for performance optimization")

                    elif any(k in f for k in ["test", "testing"]):
                        hints.append("include unit tests and validation cases")

            hints = self._deduplicate(hints, key_fn=lambda x: x.lower())

            return hints[:10]

        except Exception as e:
            log_error(f"[PATTERN_ENGINE] Code hints extraction failed → {e}")
            return []

    def build_hint_block(self, hints, file_path=None):
        try:
            if not isinstance(hints, list) or not hints:
                return ""

            clean = [
                h.strip() for h in hints
                if isinstance(h, str) and h.strip()
            ]

            if not clean:
                return ""

            text = "\n".join(f"- {h}" for h in clean[:10])
            file_info = f"\nTarget File: {file_path}" if file_path else ""

            return f"""
CODE IMPLEMENTATION HINTS:
{text}
{file_info}
""".strip()

        except Exception as e:
            log_error(f"[PATTERN_ENGINE] Hint block failed → {e}")
            return ""
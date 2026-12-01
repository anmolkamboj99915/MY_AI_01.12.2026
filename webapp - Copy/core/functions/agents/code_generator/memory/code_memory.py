from core.functions.logging.logger import log_info, log_error

try:
    from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import (
        get_top_patterns,
        get_top_mistakes
    )
except Exception:
    def get_top_patterns(*args, **kwargs):
        return []

    def get_top_mistakes(*args, **kwargs):
        return []


class CodeMemory:
    """
    CodeGenerator Memory Interface
    """

    def __init__(self):
        pass

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _normalize_features(self, features):
        return [
            str(f).lower().strip()
            for f in features
            if isinstance(f, str) and f.strip()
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

    def get_patterns(self, features=None, limit=5):
        try:
            patterns = self._safe_list(get_top_patterns(limit=limit))

            if not patterns:
                return []

            # ✅ FIX: validate features
            if not isinstance(features, (list, tuple, set)) or not features:
                result = patterns
            else:
                features = self._normalize_features(features)

                filtered = []
                for p in patterns:
                    if not isinstance(p, dict):
                        continue

                    raw_features = p.get("features", [])
                    p_features = self._normalize_features(raw_features)

                    # 🔧 fallback to content if features missing
                    if not p_features:
                        content = str(p.get("content", "")).lower()
                        if any(f in content for f in features):
                            filtered.append(p)
                        continue

                    if any(
                        f == pf or f in pf or pf in f
                        for f in features
                        for pf in p_features
                    ):
                        filtered.append(p)

                result = filtered or patterns


            # ✅ FIX: strong dedup
            result = self._deduplicate(
                result,
                key_fn=lambda x: (
                    str(x.get("content", "")).lower(),
                    str(x.get("project_name", "")).lower(),
                    str(x.get("file", "")).lower()
                )
            )

            return result[:limit]

        except Exception as e:
            log_error(f"[CODE_MEMORY] Pattern fetch failed → {e}")
            return []

    def get_mistakes(self, limit=5):
        try:
            mistakes = self._safe_list(get_top_mistakes(limit=limit))

            if not mistakes:
                return []

            mistakes = self._deduplicate(
                mistakes,
                key_fn=lambda x: (
                    str(x.get("error", "")).lower(),
                    str(x.get("file", "")).lower()
                )
            )

            return mistakes[:limit]

        except Exception as e:
            log_error(f"[CODE_MEMORY] Mistake fetch failed → {e}")
            return []

    def build_pattern_block(self, patterns):
        try:
            if not isinstance(patterns, list) or not patterns:
                return ""

            lines = []

            for p in patterns:
                if not isinstance(p, dict):
                    continue

                name = str(p.get("project_name") or "unknown_project").strip()

                # ✅ FIX: preserve feature casing
                raw_feats = p.get("features", [])
                content = str(p.get("content", "")).strip()

                if isinstance(raw_feats, list) and raw_feats:
                    feats = ", ".join(
                        str(f).strip() for f in raw_feats[:5]
                        if isinstance(f, str)
                    )
                    lines.append(f"- Use pattern from {name} → {feats}")
                elif content:
                    lines.append(f"- Pattern ({name}) → {content[:120]}")

            if not lines:
                return ""

            text = "\n".join(lines[:5])

            return f"""
SUCCESSFUL IMPLEMENTATION PATTERNS (REFERENCE THESE):
{text}
""".strip()

        except Exception as e:
            log_error(f"[CODE_MEMORY] Pattern block failed → {e}")
            return ""

    def build_mistake_block(self, mistakes):
        try:
            if not isinstance(mistakes, list) or not mistakes:
                return ""

            lines = []

            for m in mistakes:
                if not isinstance(m, dict):
                    continue

                # ✅ FIX: preserve original casing
                err = str(m.get("error") or "").strip()
                file = str(m.get("file") or "")

                if err:
                    context = f" ({file})" if file else ""
                    lines.append(f"- Avoid{context}: {err}")

            if not lines:
                return ""

            text = "\n".join(lines[:5])

            return f"""
COMMON MISTAKES TO AVOID (LEARN FROM THESE):
{text}
""".strip()

        except Exception as e:
            log_error(f"[CODE_MEMORY] Mistake block failed → {e}")
            return ""

    def build_memory_context(self, features=None):
        try:
            patterns = self.get_patterns(features=features)
            mistakes = self.get_mistakes()

            pattern_block = self.build_pattern_block(patterns)
            mistake_block = self.build_mistake_block(mistakes)

            blocks = [b for b in [pattern_block, mistake_block] if b]

            if not blocks:
                return ""

            combined = "\n\n".join(blocks)

            log_info("[CODE_MEMORY] Memory context built")
            return combined.strip()

        except Exception as e:
            log_error(f"[CODE_MEMORY] Memory context failed → {e}")
            return ""
from core.functions.logging.logger import log_info, log_error

try:
    from core.functions.memory.planner_agent_memory.planner_intelligence.github_intelligence import (
        get_trending_features
    )
except Exception:
    def get_trending_features():
        return {}


class TrendInjector:
    """
    Injects trending / modern practices into code generation
    """

    def __init__(self):
        self.global_trends = self._load_global_trends()

    def _load_global_trends(self):
        try:
            data = get_trending_features()
            return data if isinstance(data, dict) else {}
        except Exception as e:
            log_error(f"[TREND_INJECTOR] Load failed → {e}")
            return {}

    def refresh(self):
        self.global_trends = self._load_global_trends()

    def _normalize(self, items):
        # ✅ FIX 1: preserve casing for output quality
        if not isinstance(items, list):
            return []
        return [
            str(i).strip()
            for i in items
            if isinstance(i, str) and i.strip()
        ]

    def _deduplicate(self, items):
        seen = set()
        result = []

        for item in items:
            if not isinstance(item, str):
                continue

            normalized = item.strip().lower()
            key = normalized
            if key not in seen:
                seen.add(key)
                result.append(item)

        return result

    def _match_global(self, features):
        
        if not isinstance(features, (list, tuple, set)):
            return []

        if not isinstance(self.global_trends, dict):
            return []

        matched = set()

        for f in features:
            if not isinstance(f, str):
                continue

            f_lower = f.strip().lower()
            if not f_lower:
                continue

            for key, values in self.global_trends.items():
                if not isinstance(key, str):
                    continue

                key_lower = key.lower()

                if key_lower in f_lower or f_lower in key_lower:
                    if isinstance(values, list):
                        for v in values:
                            if isinstance(v, str) and v.strip():
                                matched.add(v.strip())
                    elif isinstance(values, str) and values.strip():
                        matched.add(values.strip())

        return list(matched)

    def inject(self, file_context):
        if not isinstance(file_context, dict):
            return []

        try:
            features = self._normalize(file_context.get("features", []))
            planner_trends = self._normalize(file_context.get("trending_features", []))

            # ✅ FIX 2: proper file name extraction
            file_path = str(file_context.get("file") or "").replace("\\", "/").strip().lower()
            file_name = file_path.split("/")[-1].split(".")[0]

            # ✅ FIX 3: safe related_files
            related_files = file_context.get("related_files", [])
            if not isinstance(related_files, list):
                related_files = []

            enhanced_features = list(features)
            if file_name:
                enhanced_features.append(file_name)

            for rf in related_files:
                if isinstance(rf, str):
                    clean = rf.replace("\\", "/").strip().lower()
                    name = clean.split("/")[-1].split(".")[0]
                    if name:
                        enhanced_features.append(name)

            clean_features = [
                str(f).lower().strip()
                for f in enhanced_features
                if isinstance(f, str) and f.strip()
            ]

            global_trends = self._match_global(clean_features)

            combined = planner_trends + global_trends
            combined = self._deduplicate(combined)

            if not combined:
                return []

            log_info(f"[TREND_INJECTOR] Trends injected → {len(combined)} items")
            return combined[:10]

        except Exception as e:
            log_error(f"[TREND_INJECTOR] Inject failed → {e}")
            return []

    def build_prompt_block(self, trends, file_path=None):
        try:
            if not isinstance(trends, list) or not trends:
                return ""

            clean = [
                t.strip() for t in trends
                if isinstance(t, str) and t.strip()
            ]

            if not clean:
                return ""

            trend_text = "\n".join(f"- {t}" for t in clean[:10])

            file_info = f"\nTarget File: {file_path}" if file_path else ""

            return f"""
MODERN BEST PRACTICES (APPLY WHERE RELEVANT):
{trend_text}
{file_info}
""".strip()

        except Exception as e:
            log_error(f"[TREND_INJECTOR] Prompt block failed → {e}")
            return ""
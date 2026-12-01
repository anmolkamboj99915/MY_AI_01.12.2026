from core.functions.logging.logger import log_info, log_error
import threading  
try:
    from core.functions.memory.planner_agent_memory.planner_intelligence.github_scraper import (
        GitHubScraper
    )
except Exception:
    GitHubScraper = None


class RepoPatternAdapter:
    """
    Adapts real-world repository patterns for code generation
    """

    def __init__(self):
        try:
            self.scraper = GitHubScraper() if GitHubScraper else None
        except Exception as e:
            log_error(f"[REPO_PATTERN] Scraper init failed → {e}")
            self.scraper = None
        self._lock = threading.Lock()

        self._cache = {}

    def _normalize(self, items):
        # ✅ FIX 1: preserve casing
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

            try:
                normalized = str(item).replace("\\", "/").strip()
            except Exception:
                continue
            while "\n" in normalized:
                normalized = normalized.replace("\n", " ").strip()
            key = normalized.lower()
            if key not in seen:
                seen.add(key)
                result.append(normalized)

        return result

    def _safe_features(self, features):
        # ✅ FIX 2: do not lowercase
        if isinstance(features, list):
            return [
                f.strip()
                for f in features
                if isinstance(f, str) and f.strip()
            ]
        return []

    def extract(self, features, project_type=None):
        if not self.scraper:
            log_error("[REPO_PATTERN] GitHubScraper unavailable")
            return []

        features = self._safe_features(features)

        if not features and not project_type:
            log_error("[REPO_PATTERN] No valid features or project_type")
            return []

        # ✅ FIX 3: safe project_type normalization
        project_type_clean = (
            project_type.lower().strip()
            if isinstance(project_type, str)
            else ""
        )

        normalized_features = sorted({
            str(f).lower().strip()
            for f in features
            if isinstance(f, str) and f.strip()
        })

        cache_key = (tuple(normalized_features), project_type_clean)              

        with self._lock:
            cached = self._cache.get(cache_key)

        if isinstance(cached, list):
            return list(cached)

        try:
            if not callable(getattr(self.scraper, "fetch", None)):
                log_error("[REPO_PATTERN] Invalid scraper (no fetch method)")
                return []

            data = self.scraper.fetch(features, project_type)

            if not isinstance(data, dict):
                return []

            patterns = []

            repo_patterns = data.get("repo_patterns", {})
            if isinstance(repo_patterns, dict):
                for key, values in repo_patterns.items():
                    if isinstance(key, str):
                        patterns.append(key)

                    if isinstance(values, list):
                        patterns.extend([v for v in values if isinstance(v, str)])

            # ✅ FIX 4: normalize paths WITHOUT lowercasing
            patterns = [
                p.replace("\\", "/").replace("\n", " ").strip()
                for p in patterns
                if isinstance(p, str) and p.strip()
            ]

            patterns = self._deduplicate(patterns)

            if not patterns:
                log_info("[REPO_PATTERN] No patterns found")
                return []

            patterns = patterns[:10]
            with self._lock:
                self._cache[cache_key] = patterns

            # ✅ only evict when needed
            with self._lock:
                if len(self._cache) > 100:
                    try:
                        oldest_key = next(iter(self._cache))
                        self._cache.pop(oldest_key, None)
                    except Exception:
                        pass

            log_info(f"[REPO_PATTERN] Patterns extracted → {len(patterns)}")
            return list(patterns)

        except Exception as e:
            log_error(f"[REPO_PATTERN] Extract failed → {e}")
            return []

    def build_prompt_block(self, patterns, project_name=None):
        try:
            if not isinstance(patterns, list) or not patterns:
                return ""

            clean = [
                p.strip() for p in patterns
                if isinstance(p, str) and p.strip()
            ]

            if not clean:
                return ""

            pattern_text = "\n".join(f"- {p}" for p in clean[:10])

            project_info = f"\nProject: {project_name}" if project_name else ""

            return f"""
REPOSITORY STRUCTURE PATTERNS (FOLLOW WHERE RELEVANT):
{pattern_text}
{project_info}
""".strip()

        except Exception as e:
            log_error(f"[REPO_PATTERN] Prompt block failed → {e}")
            return ""
        
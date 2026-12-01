from core.functions.logging.logger import log_info, log_error
import threading
import time

try:
    from core.functions.memory.planner_agent_memory.planner_intelligence.github_scraper import (
        GitHubScraper
    )
except Exception:
    GitHubScraper = None


class GitHubLiveLearning:
    """
    Stage-4 GitHub Live Learning

    Purpose:
    - Fetch real-world patterns from GitHub
    - Extract useful signals for code generation
    - Cache + throttle requests (safe)

    Features:
    - Rate-limited
    - Cached results
    - Safe fallback (never breaks generation)
    """

    def __init__(self, cooldown=120):
        try:
            self.scraper = GitHubScraper() if GitHubScraper else None
        except Exception as e:
            log_error(f"[GITHUB_LEARNING] Scraper init failed → {e}")
            self.scraper = None
        try:
            self.cooldown = max(int(cooldown), 30)
        except Exception:
            self.cooldown = 120

        self._cache = {}
        self._last_fetch = {}
        self._lock = threading.Lock()
        self._inflight = set()
    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _normalize_features(self, features):
        if not isinstance(features, (list, tuple, set)):
            return []
        return [
            str(f).lower().strip()
            for f in features
            if isinstance(f, str) and f.strip()
        ]

    def _deduplicate(self, items):
        seen = set()
        result = []
        for item in items:
            key = str(item).lower().strip()
            if key and key not in seen:
                seen.add(key)
                result.append(item)
        return result

    def _build_key(self, features, project_type):
        try:
            f_key = tuple(sorted(self._normalize_features(features)))
            p_key = str(project_type or "").lower().strip()
            return (f_key, p_key)
        except Exception:
            return ("", "")

    # ---------------------------
    # FETCH
    # ---------------------------

    def fetch(self, features=None, project_type=None):
        """
        Fetch patterns from GitHub safely
        """
        if not self.scraper:
            log_error("[GITHUB_LEARNING] Scraper unavailable")
            return []

        features = self._safe_list(features)
        key = self._build_key(features, project_type)

        now = time.time()

        with self._lock:
            last = self._last_fetch.get(key, 0)

            # ✅ cooldown check
            if now - last < self.cooldown:
                self._inflight.discard(key)
                return self._cache.get(key, [])

            # ✅ prevent duplicate concurrent fetch
            if key in self._inflight:
                return self._cache.get(key, [])

            self._inflight.add(key)
        
        try:
            result = {"data": None}
            result_lock = threading.Lock()

            def target():
                try:
                    scraper = self.scraper
                    if not scraper or not callable(getattr(scraper, "fetch", None)):
                        return

                    data = scraper.fetch(features, project_type)

                    with result_lock:
                        result["data"] = data

                except Exception as e:
                    log_error(f"[GITHUB_LEARNING] Fetch thread failed → {e}")

                finally:
                    try:
                        with self._lock:
                            self._inflight.discard(key)
                    except Exception:
                        pass

            t = None
            try:
                t = threading.Thread(target=target, daemon=True)
                t.start()
            except Exception as e:
                log_error(f"[GITHUB_LEARNING] Thread start failed → {e}")
                with self._lock:
                    self._inflight.discard(key)
                return self._cache.get(key, [])

            if t:
                try:
                    t.join(min(self.cooldown, 5))
                except Exception:
                    log_error("[GITHUB_LEARNING] Thread join failed")
                    with self._lock:
                        self._inflight.discard(key)
                    return self._cache.get(key, [])
            else:
                with self._lock:
                    self._inflight.discard(key)
                return self._cache.get(key, [])

            alive = False
            if t:
                try:
                    alive = t.is_alive()
                except Exception:
                    alive = False

            if alive:
                log_error("[GITHUB_LEARNING] Fetch timeout")

                with self._lock:
                    self._inflight.discard(key)

                return self._cache.get(key, [])

            with result_lock:
                data = result.get("data")

            if not isinstance(data, dict) or not data:
                with self._lock:
                    self._inflight.discard(key)
                return self._cache.get(key, [])

            patterns = self._extract_patterns(data)

            with self._lock:
                if patterns:
                    self._cache[key] = patterns
                self._last_fetch[key] = now
                self._inflight.discard(key)  # ✅ release lock

            log_info(f"[GITHUB_LEARNING] Patterns fetched → {len(patterns)}")
                
            return patterns

        except Exception as e:
            log_error(f"[GITHUB_LEARNING] Fetch failed → {e}")
            with self._lock:
                self._inflight.discard(key)
            return self._cache.get(key, [])

    # ---------------------------
    # EXTRACT
    # ---------------------------

    def _extract_patterns(self, data):
        try:
            data = self._safe_dict(data)

            patterns = []

            repo_patterns = data.get("repo_patterns", {})

            if isinstance(repo_patterns, dict):
                for key, values in repo_patterns.items():
                    if isinstance(key, str) and key.strip():
                        patterns.append(key.strip())

                    if isinstance(values, list):
                        patterns.extend([
                            v for v in values
                            if isinstance(v, str)
                        ])

            patterns = [
                str(p).replace("\\", "/").replace("\n", " ").strip()
                for p in patterns
                if isinstance(p, str) and p.strip()
            ]

            patterns = self._deduplicate(patterns)
                
            return patterns[:15]

        except Exception as e:
            log_error(f"[GITHUB_LEARNING] Extract failed → {e}")
            return []

    # ---------------------------
    # CONTEXT BLOCK
    # ---------------------------

    def build_prompt_block(self, patterns, project_name=None):
        try:
            if not isinstance(patterns, list) or not patterns:
                return ""

            clean = [
                p.strip()
                for p in patterns
                if isinstance(p, str) and p.strip()
            ]

            if not clean:
                return ""

            text = "\n".join(f"- {p}" for p in clean[:10])

            project_info = f"\nProject: {project_name}" if project_name else ""
            
            return f"""
LIVE GITHUB PATTERNS (REAL-WORLD REFERENCES):
{text}
{project_info}
""".strip()

        except Exception as e:
            log_error(f"[GITHUB_LEARNING] Prompt block failed → {e}")
            return ""

    # ---------------------------
    # HIGH-LEVEL API
    # ---------------------------

    def inject(self, features=None, project_type=None):
        """
        Full pipeline:
        fetch → build block
        """
        try:
            patterns = self.fetch(features, project_type)

            if not patterns:
                return ""

            block = self.build_prompt_block(patterns, project_name=project_type)
        
            return block

        except Exception as e:
            log_error(f"[GITHUB_LEARNING] Inject failed → {e}")
            return ""

    # ---------------------------
    # MANUAL CONTROL
    # ---------------------------

    def clear_cache(self):
        with self._lock:
            self._cache.clear()
            self._last_fetch.clear()

        log_info("[GITHUB_LEARNING] Cache cleared")
        
        
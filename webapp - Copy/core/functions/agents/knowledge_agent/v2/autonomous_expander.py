import threading

from core.functions.logging.logger import log_info


class AutonomousExpander:
    """
    Stage 29 — Autonomous Knowledge Expansion

    Purpose:
    - detect knowledge gaps
    - trigger controlled learning
    - expand knowledge base automatically

    RULES:
    - NO loops
    - NO recursion
    - SINGLE trigger only
    - safe + bounded
    """

    FAILURE_THRESHOLD = 2

    def __init__(self, builder=None, failure_memory=None):
        self.builder = builder
        self.failure_memory = failure_memory
        self._lock = threading.Lock()
        self._active = False

    def run(self, query, techs):
        if not isinstance(query, str):
            query = str(query or "")
        
        if not self.builder or not self.failure_memory:
            return
        
        if not isinstance(techs, (list, tuple)):
            techs = [techs] if techs else []

        try:
            failures = self.failure_memory.get_all()

            if not isinstance(failures, (list, tuple)):
                return

            failures = failures[-20:]

            if not failures:
                return

            # ---------------------------
            # 1. DETECT REPEATED FAILURES
            # ---------------------------
            match_count = 0
            q_words = set(query.lower().split())
            for f in failures:
                if not isinstance(f, dict):
                    continue

                fq = f.get("query", "")

                if fq:
                    f_words = set(fq.lower().split())

                    common = q_words & f_words

                    # require meaningful overlap (at least 2 words)
                    if len(common) >= 2:
                        match_count += 1

            # ---------------------------
            # 2. TRIGGER LEARNING
            # ---------------------------
            if match_count >= self.FAILURE_THRESHOLD:
                log_info("[AUTO_EXPANDER] Triggered learning")

                should_start = False

                with self._lock:
                    if not self._active:
                        self._active = True
                        should_start = True

                if not should_start:
                    return

                def _learn_async():
                    try:
                        for tech in techs:
                            urls = self._get_urls(tech)

                            if urls:
                                try:
                                    self.builder.build_from_urls(tech, urls)
                                except Exception:
                                    continue
                    finally:
                        try:
                            with self._lock:
                                self._active = False
                        except Exception:
                            pass

                try:
                    threading.Thread(
                        target=_learn_async,
                        daemon=True
                    ).start()
                except Exception:
                    with self._lock:
                        self._active = False

        except Exception:
            pass

    # ----------------------------------------

    def _get_urls(self, tech):
        sources = {
            "python": ["https://docs.python.org/3/tutorial/"],
            "django": ["https://docs.djangoproject.com/en/stable/"],
            "react": ["https://react.dev/learn"],
            "javascript": ["https://developer.mozilla.org/en-US/docs/Web/JavaScript"],
        }

        return sources.get(str(tech).lower(), [])
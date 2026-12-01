import threading
from core.functions.logging.logger import log_info
from ..constants import MAX_CACHE_MEMORY

class CacheMemory:
    """
    Stage 12.5 — Fast Cache Memory

    Purpose:
    - store recent query → result mappings
    - provide instant responses for repeated queries
    - reduce pipeline load

    Characteristics:
    - exact-match only (no fuzzy logic)
    - small + fast
    - FIFO eviction

    Rules:
    - NO heavy processing
    - NO retrieval
    - NO ranking
    """

    MAX_ENTRIES = MAX_CACHE_MEMORY
    MAX_RESULT_LENGTH = 5000  # hard cap to prevent memory bloat
    
    def __init__(self):
        self._cache = {}
        self._order = []
        self._lock = threading.Lock()

    # --------------------------------------------------
    # STORE
    # --------------------------------------------------

    def store(self, query, result):
        try:
            with self._lock:
                if not isinstance(query, str) or not query.strip():
                    return

                if not isinstance(result, str) or not result.strip():
                    return

                key = query.strip().lower()

                # update existing (move to end)
                if key in self._order:
                    self._order.remove(key)

                if isinstance(self.MAX_ENTRIES, int) and self.MAX_ENTRIES > 0 and len(self._order) >= self.MAX_ENTRIES:
                    oldest = self._order.pop(0)
                    self._cache.pop(oldest, None)

                cleaned_result = result.strip()

                if len(cleaned_result) > self.MAX_RESULT_LENGTH:
                    cleaned_result = cleaned_result[:self.MAX_RESULT_LENGTH]

                self._cache[key] = cleaned_result
                self._order.append(key)

                log_info(f"[CACHE] stored={len(self._cache)}")

        except Exception:
            pass

    # --------------------------------------------------
    # GET
    # --------------------------------------------------

    def get(self, query):
        try:
            with self._lock:
                if not isinstance(query, str):
                    query = str(query or "")

                key = query.strip().lower()

                result = self._cache.get(key)

                if result:
                    log_info("[CACHE] HIT")
                    return result

        except Exception:
            pass

        return None

    # --------------------------------------------------
    # CLEAR (optional utility)
    # --------------------------------------------------

    def clear(self):
        with self._lock:
            self._cache.clear()
            self._order.clear()
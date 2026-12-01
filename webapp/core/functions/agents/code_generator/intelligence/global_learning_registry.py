import json
import os
import threading
import time

from core.functions.logging.logger import log_info, log_error

try:
    from .vector_memory_engine import VectorMemoryEngine
except Exception:
    VectorMemoryEngine = None


class GlobalLearningRegistry:
    """
    Stage-7 Global Learning Registry

    PURPOSE:
    - Persist cross-project learning
    - Store patterns, mistakes, improvements globally
    - Provide safe, lightweight retrieval

    DESIGN:
    - File-based (JSON) → safe + simple
    - Thread-safe
    - Deduplicated storage
    - Size-controlled (auto-trim)
    """

    def __init__(self, storage_path=None, max_items=2000):
        self.storage_path = storage_path or self._default_path()
        try:
            self.max_items = max(int(max_items), 100)
        except Exception:
            self.max_items = 2000
        self._lock = threading.RLock()
        self._cache = None
        try:
            self.vector = VectorMemoryEngine() if VectorMemoryEngine else None
        except Exception:
            self.vector = None

    # -----------------------------
    # PATH
    # -----------------------------

    def _default_path(self):
        try:
            base_dir = os.path.dirname(__file__)
            return os.path.join(base_dir, "global_learning.json")
        except Exception:
            return "global_learning.json"

    # -----------------------------
    # SAFE HELPERS
    # -----------------------------

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _normalize_key(self, item):
        try:
            item = item if isinstance(item, dict) else {}
            content = str(item.get("content", "")).lower().strip()
            ltype = str(item.get("type", "")).lower().strip()
            return f"{ltype}:{content}"
        except Exception:
            return ""

    # -----------------------------
    # LOAD / SAVE
    # -----------------------------

    def _load(self):
        if self._cache is not None:
            with self._lock:
                return [dict(item) for item in self._cache]

        if not os.path.exists(self.storage_path):
            with self._lock:
                self._cache = []
            return []

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                data = []

            with self._lock:
                self._cache = [dict(item) for item in data]
                return [dict(item) for item in self._cache]

        except Exception as e:
            log_error(f"[GLOBAL_REGISTRY] Load failed → {e}")

            # 🔥 FIX: attempt recovery instead of silent wipe
            try:
                backup_path = self.storage_path + ".corrupt"
                if os.path.exists(self.storage_path):
                    os.replace(self.storage_path, backup_path)
                    log_error(f"[GLOBAL_REGISTRY] Corrupt file moved → {backup_path}")
            except Exception as e2:
                log_error(f"[GLOBAL_REGISTRY] Backup failed → {e2}")

            with self._lock:
                self._cache = []

            return []

    def _save(self, data):
        try:
            dir_name = os.path.dirname(self.storage_path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)

            temp_path = self.storage_path + ".tmp"

            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
                
            os.replace(temp_path, self.storage_path)
            with self._lock:
                self._cache = [dict(item) for item in data]

        except Exception as e:
            log_error(f"[GLOBAL_REGISTRY] Save failed → {e}")
            
    # -----------------------------
    # STORE
    # -----------------------------

    def store(self, item):
        """
        Store single learning item
        """
        try:
            item = self._safe_dict(item)
            content = str(item.get("content") or "").strip()

            if not content:
                return

            item["timestamp"] = time.time()
            
            
            with self._lock:
                data = self._load()
                key = self._normalize_key(item)
                existing_keys = {
                    k for i in data
                    if (k := self._normalize_key(i))
                }

                if key and key in existing_keys:
                    return

                data.append(item)

                if len(data) > self.max_items:
                    data = sorted(
                        data,
                        key=lambda x: x.get("timestamp", 0),
                        reverse=True
                    )[:self.max_items]

            self._save(data)
            
            # 🔥 SEMANTIC MEMORY STORE
            try:
                if self.vector:
                    content_val = str(item.get("content") or "").strip()
                    if content_val:
                        self.vector.store(
                            content=content_val,
                            metadata={
                                "type": item.get("type"),
                                "timestamp": item.get("timestamp")
                            }
                        )
            except Exception as e:
                log_error(f"[GLOBAL_REGISTRY] Vector store failed → {e}")

        except Exception as e:
            log_error(f"[GLOBAL_REGISTRY] Store failed → {e}")

    # -----------------------------
    # FETCH
    # -----------------------------

    def fetch(self, limit=50):
        """
        Fetch latest learning items
        """
        try:
            data = self._load()

            if not data:
                return []

            data = sorted(
                data,
                key=lambda x: x.get("timestamp", 0),
                reverse=True
            )

            limit = limit if isinstance(limit, int) and limit > 0 else 50
            return data[:limit]

        except Exception as e:
            log_error(f"[GLOBAL_REGISTRY] Fetch failed → {e}")
            return []

    # -----------------------------
    # FILTERED FETCH
    # -----------------------------

    def fetch_by_type(self, types=None, limit=50):
        try:
            types = [
                str(t).lower().strip()
                for t in (types or [])
                if isinstance(t, str)
            ]

            data = self._load()

            if not data:
                return []

            filtered = []

            for item in data:
                ltype = str(item.get("type") or "").lower()
                if not types or ltype in types:
                    filtered.append(item)

            filtered = sorted(
                filtered,
                key=lambda x: x.get("timestamp", 0),
                reverse=True
            )

            limit = limit if isinstance(limit, int) and limit > 0 else 50
            return filtered[:limit]

        except Exception as e:
            log_error(f"[GLOBAL_REGISTRY] Filter fetch failed → {e}")
            return []

    # -----------------------------
    # STATS
    # -----------------------------

    def stats(self):
        try:
            data = self._load()

            type_count = {}

            for item in data:
                t = str(item.get("type") or "unknown").lower()
                type_count[t] = type_count.get(t, 0) + 1

            return {
                "total_items": len(data),
                "types": type_count
            }

        except Exception as e:
            log_error(f"[GLOBAL_REGISTRY] Stats failed → {e}")
            return {
                "total_items": 0,
                "types": {}
            }

    # -----------------------------
    # CLEAR (SAFE)
    # -----------------------------

    def clear(self):
        try:
            self._save([])
            log_info("[GLOBAL_REGISTRY] Cleared")
        except Exception as e:
            log_error(f"[GLOBAL_REGISTRY] Clear failed → {e}")
            
    # -----------------------------
    # SEMANTIC SEARCH (NEW)
    # -----------------------------

    def semantic_search(self, query, limit=5):
        """
        Meaning-based search across learning
        """
        try:
            if not self.vector or not query:
                return []

            return self.vector.search(query, limit=limit)

        except Exception as e:
            log_error(f"[GLOBAL_REGISTRY] Semantic search failed → {e}")
            return []
        
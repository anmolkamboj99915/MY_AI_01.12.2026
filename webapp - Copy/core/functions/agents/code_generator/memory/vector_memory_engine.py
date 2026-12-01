import math
import threading
import hashlib

from core.functions.logging.logger import log_info, log_error


class VectorMemoryEngine:
    """
    Stage-15: Semantic Vector Memory Engine

    PURPOSE:
    - Store knowledge as vectors
    - Retrieve by semantic similarity
    - Enable meaning-based intelligence

    DESIGN:
    - Lightweight (no external ML dependency)
    - Deterministic embedding (hash-based)
    - Thread-safe
    """

    def __init__(self):
        self._store = []
        self._lock = threading.Lock()

    # -----------------------------
    # EMBEDDING (LIGHTWEIGHT)
    # -----------------------------

    def _embed(self, text):
        """
        Convert text into deterministic vector
        """
        try:
            if not isinstance(text, str):
                return []

            text = text.lower().strip()

            # simple token hashing
            words = text.split()
            vector = [0.0] * 64

            for w in words:
                h = int(hashlib.md5(w.encode()).hexdigest(), 16)
                idx = h % 64
                vector[idx] += 1.0

            # normalize
            norm = math.sqrt(sum(v * v for v in vector))
            if norm > 0:
                vector = [v / norm for v in vector]

            return vector

        except Exception:
            return []

    # -----------------------------
    # STORE
    # -----------------------------

    def store(self, content, metadata=None):
        try:
            if not content:
                return False

            vector = self._embed(content)

            # 🔧 FIX: skip invalid embeddings
            if not vector:
                return False

            item = {
                "content": content,
                "vector": vector,
                "metadata": metadata if isinstance(metadata, dict) else {}
            }

            with self._lock:
                # 🔧 FIX: prevent duplicate content
                content_norm = str(content).strip().lower()

                for existing in self._store:
                    existing_norm = str(existing.get("content", "")).strip().lower()
                    if existing_norm == content_norm:
                        return True
                self._store.append(item)

            log_info(f"[VECTOR] Stored → {content[:40]}")
            return True

        except Exception as e:
            log_error(f"[VECTOR] Store failed → {e}")
            return False

    # -----------------------------
    # SEARCH
    # -----------------------------

    def search(self, query, limit=5):
        try:
            if not query:
                return []

            q_vec = self._embed(query)

            results = []

            with self._lock:
                for item in self._store:
                    score = self._cosine_similarity(q_vec, item.get("vector"))
                    if score > 0:
                        results.append({
                            "content": item.get("content"),
                            "score": score,
                            "metadata": item.get("metadata")
                        })

            results = sorted(results, key=lambda x: x["score"], reverse=True)

            return results[:limit]

        except Exception as e:
            log_error(f"[VECTOR] Search failed → {e}")
            return []

    # -----------------------------
    # SIMILARITY
    # -----------------------------

    def _cosine_similarity(self, v1, v2):
        try:
            if not v1 or not v2:
                return 0.0

            return sum(a * b for a, b in zip(v1, v2))
        except Exception:
            return 0.0

    # -----------------------------
    # UTIL
    # -----------------------------

    def size(self):
        try:
            with self._lock:
                return len(self._store)
        except Exception:
            return 0

    def clear(self):
        try:
            with self._lock:
                self._store.clear()
            log_info("[VECTOR] Cleared")
        except Exception:
            pass
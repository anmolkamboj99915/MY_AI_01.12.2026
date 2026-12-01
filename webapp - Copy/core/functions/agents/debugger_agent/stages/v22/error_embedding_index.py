import threading
import re
from collections import defaultdict
from core.functions.logging.logger import log_error


class ErrorEmbeddingIndex:
    """
    Stage-22: Error Embedding Index (Lightweight Similarity Engine)

    Purpose:
    - Convert error messages → token embeddings
    - Store index of past errors
    - Retrieve similar errors efficiently

    Design:
    - No ML, no external libs
    - Token-based similarity (Jaccard + overlap scoring)
    - Fast in-memory index
    """

    def __init__(self, max_items=2000):
        self.max_items = max(int(max_items), 200)
        self._lock = threading.RLock()

        # storage
        self._errors = []  # list of {message, tokens}
        self._inverted_index = defaultdict(set)  # token → set(index)

    # =========================
    # PUBLIC API
    # =========================

    def add(self, error):
        """
        Add error into index
        """
        try:
            msg = self._extract_message(error)
            if not msg:
                return False

            tokens = self._tokenize(msg)
            if not tokens:
                return False

            with self._lock:
                if len(self._errors) >= self.max_items:
                    self._trim()

                idx = len(self._errors)

                self._errors.append({
                    "message": msg,
                    "tokens": tokens
                })

                for t in tokens:
                    self._inverted_index[t].add(idx)

            return True

        except Exception as e:
            log_error(f"[EMBED_INDEX] add failed → {e}")
            return False

    def search(self, error, top_k=3):
        try:
            msg = self._extract_message(error)
            if not msg:
                return []

            query_tokens = self._tokenize(msg)
            if not query_tokens:
                return []

            with self._lock:
                candidates = self._get_candidates(query_tokens)

                scored = []

                for idx in candidates:
                    if idx >= len(self._errors):
                        continue

                    item = self._errors[idx]
                    score = self._similarity(query_tokens, item["tokens"])

                    if score > 0:
                        scored.append({
                            "message": item["message"],
                            "score": score
                        })

            scored.sort(key=lambda x: x["score"], reverse=True)

            return scored[:top_k]

        except Exception as e:
            log_error(f"[EMBED_INDEX] search failed → {e}")
            return []

    def size(self):
        try:
            return len(self._errors)
        except Exception:
            return 0

    # =========================
    # INTERNAL
    # =========================

    def _extract_message(self, error):
        try:
            if isinstance(error, dict):
                msg = error.get("message") or error.get("error")
                if isinstance(msg, str):
                    return msg.strip().lower()
            elif isinstance(error, str):
                return error.strip().lower()
        except Exception:
            return ""
        return ""

    def _tokenize(self, text):
        try:
            # remove symbols, split words
            words = re.findall(r"[a-zA-Z0-9_]+", text.lower())

            # remove noise tokens
            stopwords = {
                "the", "is", "at", "on", "in", "and",
                "a", "to", "of", "for", "with"
            }

            tokens = [w for w in words if w not in stopwords and len(w) > 2]

            return set(tokens)

        except Exception:
            return set()

    def _get_candidates(self, tokens):
        try:
            candidate_indices = set()

            for t in tokens:
                if t in self._inverted_index:
                    candidate_indices.update(self._inverted_index[t])

            return candidate_indices

        except Exception:
            return set()

    def _similarity(self, t1, t2):
        """
        Jaccard + overlap hybrid
        """
        try:
            if not t1 or not t2:
                return 0

            intersection = len(t1 & t2)
            union = len(t1 | t2)

            if union == 0:
                return 0

            jaccard = intersection / union
            overlap = intersection / min(len(t1), len(t2))

            return (jaccard * 0.6) + (overlap * 0.4)

        except Exception:
            return 0

    def _trim(self):
        """
        Prevent memory explosion
        """
        try:
            # remove oldest 25%
            remove_count = int(len(self._errors) * 0.25)
            if remove_count <= 0:
                return

            self._errors = self._errors[remove_count:]

            # rebuild inverted index
            self._rebuild_index()

        except Exception as e:
            log_error(f"[EMBED_INDEX] trim failed → {e}")

    def _rebuild_index(self):
        try:
            self._inverted_index.clear()

            for idx, item in enumerate(self._errors):
                for t in item["tokens"]:
                    self._inverted_index[t].add(idx)

        except Exception as e:
            log_error(f"[EMBED_INDEX] rebuild failed → {e}")
import math
import re
from collections import Counter

from core.logger import log_error


class VectorStore:
    """
    PURPOSE:
    - Store and retrieve similar code snippets / issues
    - Enable basic semantic matching (lightweight)
    """

    def __init__(self):
        self.store = []
        self._seen = set()

    # ------------------ PUBLIC ------------------ #

    def add(self, text: str):
        try:
            if not text or not text.strip():
                return

            normalized = text.strip().lower()

            if normalized in self._seen:
                return

            vector = self._vectorize(normalized)

            MAX_ITEMS = 1000  # or move to Settings

            self.store.append({
                "text": text,
                "vector": vector
            })

            self._seen.add(normalized)

            # enforce limit
            if len(self.store) > MAX_ITEMS:
                removed = self.store.pop(0)
                try:
                    self._seen.discard(removed["text"].strip().lower())
                except Exception:
                    pass

        except Exception as e:
            log_error(f"[VECTOR] Add failed: {e}")

    def search(self, query: str, top_k: int = 3) -> list:
        try:
            if not query or not query.strip():
                return []

            normalized_query = query.strip().lower()
            query_vec = self._vectorize(normalized_query)

            scored = []

            for item in self.store:
                score = self._cosine_similarity(query_vec, item["vector"])
                scored.append((score, item["text"]))

            scored.sort(reverse=True, key=lambda x: x[0])

            # ✅ return relevant results with tuned threshold
            return [
                text
                for score, text in scored[:top_k]
                if score > 0.15
            ]

        except Exception as e:
            log_error(f"[VECTOR] Search failed: {e}")
            return []

    def clear(self):
        self.store.clear()
        self._seen.clear()

    # ------------------ INTERNAL ------------------ #

    def _vectorize(self, text: str) -> Counter:
        tokens = self._tokenize(text)
        return Counter(tokens)

    def _tokenize(self, text: str) -> list:
        if not text:
            return []

        text = text.lower()

        # better tokenization for code + identifiers
        tokens = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*", text)

        return tokens

    def _cosine_similarity(self, vec1: Counter, vec2: Counter) -> float:
        intersection = set(vec1.keys()) & set(vec2.keys())

        dot_product = sum(vec1[x] * vec2[x] for x in intersection)

        norm1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
        norm2 = math.sqrt(sum(v ** 2 for v in vec2.values()))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)
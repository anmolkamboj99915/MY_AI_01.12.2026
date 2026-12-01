from core.functions.logging.logger import log_info


class ChunkManager:
    """
    Stage 17 — Chunk Manager (Embedding Control Foundation)

    Purpose:
    - normalize chunks
    - remove noise
    - control chunk size
    - prioritize useful content (especially code-aware)

    Rules:
    - NO retrieval
    - NO ranking
    - NO external calls
    - deterministic only

    Behavior:
    - deduplicate
    - trim large chunks
    - filter low-signal noise
    - boost code chunks when detected
    """

    MAX_CHUNK_LENGTH = 1200
    MIN_CHUNK_LENGTH = 20

    def run(self, chunks, code_signal=None):
        if not isinstance(chunks, (list, tuple)):
            return []

        cleaned_chunks = []
        seen = set()

        has_code = False
        if isinstance(code_signal, dict):
            has_code = code_signal.get("has_code", False)

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue
            
            # HARD LIMIT (safe trim)
            if len(text) > 5000:
                text = text[:5000]
                if "\n" in text:
                    text = text.rsplit("\n", 1)[0]

            # ---------------------------
            # FILTER SHORT NOISE
            # ---------------------------
            if len(text) < self.MIN_CHUNK_LENGTH:
                if len(text.split()) < 3:
                    continue
            
            # ---------------------------
            # TRIM LONG CHUNKS
            # ---------------------------
            if len(text) > self.MAX_CHUNK_LENGTH:
                text = self._trim_chunk(text)

            # ---------------------------
            # NORMALIZE (AFTER TRIM)
            # ---------------------------
            fingerprint = text.lower().strip()[:200] + text.lower().strip()[-100:] + str(len(text))

            if fingerprint in seen:
                continue

            # ---------------------------
            # LIGHT QUALITY FILTER
            # ---------------------------
            if not self._is_valid_chunk(text):
                continue
            
            seen.add(fingerprint)
            cleaned_chunks.append(text)

        # ---------------------------
        # CODE PRIORITIZATION
        # ---------------------------
        if has_code:
            prioritized = self._prioritize_code_chunks(cleaned_chunks)

            # SAFETY: never drop everything
            if prioritized:
                cleaned_chunks = prioritized
        
        try:
            log_info(f"[CHUNK_MANAGER] → {len(cleaned_chunks)} chunks")
        except Exception:
            pass

        return cleaned_chunks

    # ---------------------------
    # HELPERS
    # ---------------------------

    def _trim_chunk(self, text):
        """
        Trim safely without breaking structure
        """
        trimmed = text[:self.MAX_CHUNK_LENGTH]

        if "\n" in trimmed:
            return trimmed.rsplit("\n", 1)[0]

        return trimmed

    def _is_valid_chunk(self, text):
        """
        Basic quality filter
        """
        if text.count(" ") < 3:
            # allow short technical chunks (important for errors/imports)
            if not any(k in text.lower() for k in ["import", "error", "module", "path"]):
                return False

        t = text.lower()

        noise_patterns = [
            "previous topic",
            "next topic",
            "show source",
            "navigation",
            "index modules",
            "theme auto",
            "report a bug",
        ]

        noise_hits = sum(1 for n in noise_patterns if n in t)
        noise_chars = sum(t.count(n) * len(n) for n in noise_patterns)
        noise_ratio = noise_chars / max(1, len(text))
        if noise_hits >= 5 and noise_ratio > 0.12:
            return False

        useful_signals = [
            "error",
            "fix",
            "import",
            "module",
            "install",
            "pip",
            "path",
            "package",
        ]

        if len(text) > 120 and not any(s in t for s in useful_signals):
            weak_signals = [
                "introduction",
                "overview",
                "welcome",
                "tutorial",
                "documentation",
            ]

            if any(w in t for w in weak_signals):
                if len(text) > 300:
                    return False

        # reject too repetitive text
        words = text.split()

        # detect code-like content
        is_code_like = (
            "def " in t or
            "class " in t or
            "import " in t or
            "return " in t or
            ("(" in text and ")" in text and any(k in t for k in ["def ", "return ", "import "]))
        )

        # relaxed repetition rule for code
        if len(words) > 10:
            if is_code_like:
                threshold = max(3, int(len(words) * 0.15))
            else:
                threshold = max(3, int(len(words) * 0.3))

            if len(set(words)) < threshold:
                return False

        return True

    def _prioritize_code_chunks(self, chunks):
        """
        Move code-like chunks earlier
        """

        def is_code_like(text):
            t = text.lower()
            return (
                "def " in t or
                "class " in t or
                "import " in t or
                "return " in t or
                ("(" in text and ")" in text and any(k in t for k in ["def ", "return ", "import "]))
            )

        code_chunks = []
        normal_chunks = []

        for c in chunks:
            if is_code_like(c):
                code_chunks.append(c)
            else:
                normal_chunks.append(c)

        return code_chunks + normal_chunks
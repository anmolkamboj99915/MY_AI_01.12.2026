class PatchChain:
    """
    Controls sequential patch quality.

    Purpose:
    - prevent degradation during multi-step patching
    - accept only improvements
    - reject harmful intermediate states
    """

    MAX_HISTORY = 20

    def __init__(self):
        self.history = []

    def is_better(self, before_code, candidate_code):
        """
        Decide whether candidate_code is better than before_code

        :param before_code: previous state
        :param candidate_code: new state
        :return: bool
        """

        if not isinstance(before_code, str):
            before_code = str(before_code or "")

        if not isinstance(candidate_code, str):
            candidate_code = str(candidate_code or "")

        # --- 1. Must be different ---
        if before_code == candidate_code:
            return False

        # --- 2. Reject empty or destructive results ---
        if not candidate_code.strip():
            return False

        # --- 3. Basic size sanity ---
        before_len = len(before_code)
        after_len = len(candidate_code)

        # Too aggressive shrink → likely destructive
        if after_len < before_len * 0.4:
            return False

        # Too large explosion → risky
        if after_len > before_len * 3:
            return False

        # --- 4. Syntax safety check ---
        if not self._is_syntax_valid(candidate_code):
            return False

        # --- 5. Heuristic improvement scoring ---
        score = self._score(candidate_code)

        if score < 0:
            return False

        # --- 6. Accept and record ---
        self._record(candidate_code)

        return True

    def _is_syntax_valid(self, code):
        """
        Quick syntax validation using compile
        """
        try:
            compile(code, "<patch_chain>", "exec")
            return True
        except Exception:
            return False

    def _score(self, code):
        """
        Lightweight quality scoring
        """
        try:
            score = 0
            lowered = code.lower()

            keywords = [
                "import",
                "def ",
                "class ",
                "return",
                "try:",
                "except"
            ]

            for kw in keywords:
                if kw in lowered:
                    score += 1

            # Penalize suspicious patterns
            if "pass\npass" in lowered:
                score -= 2

            return score
        except Exception:
            return 0

    def _record(self, code):
        """
        Track recent accepted states
        """
        try:
            self.history.append(code[:500])
            if len(self.history) > self.MAX_HISTORY:
                self.history = self.history[-self.MAX_HISTORY:]
        except Exception:
            pass

    def last_states(self):
        """
        Debug helper
        """
        return self.history
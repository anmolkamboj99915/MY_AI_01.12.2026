class SemanticScorer:
    """
    Evaluates quality of a fix using lightweight semantic heuristics.

    Goals:
    - ensure meaningful change happened
    - ensure error context is reduced
    - avoid useless/no-op fixes
    """

    MIN_SCORE_THRESHOLD = 10
    MAX_CODE_LENGTH = 1_000_000

    def score(self, before, after, error_context):
        if not isinstance(before, str):
            before = str(before or "")

        if not isinstance(after, str):
            after = str(after or "")

        if not isinstance(error_context, str):
            error_context = str(error_context or "")

        before = before[:self.MAX_CODE_LENGTH]
        after = after[:self.MAX_CODE_LENGTH]
        error_context = error_context.lower()

        score = 0

        # ---------------- CHANGE DETECTION ----------------
        if before != after:
            score += 20
        else:
            return 0  # no change → immediate fail

        # ---------------- SIZE IMPACT ----------------
        size_diff = abs(len(after) - len(before))
        if size_diff > 0:
            score += min(10, size_diff // 50)

        # ---------------- ERROR REDUCTION ----------------
        if error_context:
            if error_context not in after.lower():
                score += 30
            else:
                score -= 10

        # ---------------- SYNTAX SIGNAL ----------------
        syntax_keywords = [
            "import",
            "def ",
            "class ",
            "return",
            "try:",
            "except"
        ]

        for kw in syntax_keywords:
            if kw in after:
                score += 2

        # ---------------- PENALTY: SUSPICIOUS SHRINK ----------------
        if len(after) < len(before) * 0.5:
            score -= 15

        # ---------------- NORMALIZE ----------------
        if score < 0:
            return 0

        return score

    def is_acceptable(self, score):
        if not isinstance(score, (int, float)):
            return False
        return score >= self.MIN_SCORE_THRESHOLD
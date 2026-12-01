class Scorer:
    """
    PURPOSE:
    - Evaluate improvement between iterations
    - Help loop decide when to stop

    STRATEGY:
    - Penalize number of issues
    - Penalize runtime instability
    - Reward clean execution

    GUARANTEE:
    - Deterministic scoring
    - Never raises exception
    - Always returns int (0–100)
    """

    def score(self, issues_count: int, runtime_ok: bool) -> int:
        try:
            score = 100

            # ✅ safe normalization
            safe_issues = max(0, issues_count) if isinstance(issues_count, int) else 0

            # ✅ smoother penalty curve (better improvement tracking)
            if safe_issues > 0:
                score -= (safe_issues * 3) + 2  # small base penalty

            # ✅ balanced runtime penalty (avoid overkill)
            if not runtime_ok:
                score -= 30

                # extra penalty only for severe cases
                if safe_issues > 5:
                    score -= 5

            # clamp
            if score < 0:
                return 0
            if score > 100:
                return 100

            return score

        except Exception:
            return 0
        
    def score_patch(self, old_code: str, new_code: str, issues: list) -> int:
        """
        PURPOSE:
        - Evaluate quality of a patch BEFORE applying

        SIGNALS:
        - Syntax validity
        - Change size
        - Issue alignment
        - Structural safety
        """

        try:
            import ast

            score = 100

            # ---------------------------
            # 1. Syntax check
            # ---------------------------
            try:
                ast.parse(new_code)
            except Exception:
                return 0  # immediate reject

            # ---------------------------
            # 2. Change size penalty
            # ---------------------------
            try:
                base = max((len(new_code) + len(old_code)) // 2, 1)
                diff_ratio = abs(len(new_code) - len(old_code)) / base

                if diff_ratio > 0.5:
                    score -= 40
                elif diff_ratio > 0.3:
                    score -= 25
                elif diff_ratio > 0.1:
                    score -= 10

            except Exception:
                pass

            # ---------------------------
            # 3. Full rewrite detection
            # ---------------------------
            if old_code.strip() != new_code.strip():
                if len(new_code.splitlines()) > len(old_code.splitlines()) * 2:
                    score -= 30

            # ---------------------------
            # 4. Issue relevance (basic)
            # ---------------------------
            issue_text = str(issues).lower()

            if "nameerror" in issue_text or "not defined" in issue_text:
                if " = None" in new_code:
                    score += 5  # expected fix pattern

            if "expected ':'" in issue_text:
                if ":" in new_code:
                    score += 5

            # ---------------------------
            # 5. Dangerous patterns
            # ---------------------------
            dangerous = [
                "exec(",
                "eval(",
                "__import__("
            ]

            if any(d in new_code for d in dangerous):
                score -= 50

            # ---------------------------
            # clamp
            # ---------------------------
            return max(0, min(100, score))

        except Exception:
            return 0
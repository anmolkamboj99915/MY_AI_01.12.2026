class ValidationEngine:
    """
    Combines:
    - sandbox execution
    - test runner
    - semantic scoring

    Produces ONE final decision.
    """

    def validate(
        self,
        sandbox_result,
        test_result,
        semantic_score,
        semantic_threshold=0.5
    ):
        # ---------------- SANDBOX ----------------
        if not isinstance(sandbox_result, dict):
            return {"success": False, "reason": "invalid_sandbox"}

        if not sandbox_result.get("success"):
            return {
                "success": False,
                "reason": "sandbox_failed",
                "details": sandbox_result.get("error") or sandbox_result.get("stderr")
            }

        # ---------------- TESTS ----------------
        if test_result is None:
            # 🔒 restore backward compatibility
            test_result = {"success": True}

        if not isinstance(test_result, dict):
            return {"success": False, "reason": "invalid_test_result"}

        if not test_result.get("success"):
            return {
                "success": False,
                "reason": "tests_failed",
                "details": test_result.get("error") or test_result.get("stdout")
            }

        # ---------------- SEMANTIC ----------------
        if not isinstance(semantic_score, (int, float)):
            return {"success": False, "reason": "invalid_score"}

        semantic_score = max(0.0, min(1.0, float(semantic_score)))

        if semantic_score < semantic_threshold:
            return {
                "success": False,
                "reason": "low_semantic_score",
                "details": semantic_score
            }

        return {"success": True, "reason": None}
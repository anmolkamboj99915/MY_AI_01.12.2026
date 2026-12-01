from core.functions.logging.logger import log_info, log_error
from .iteration_state import IterationState


class SelfHealingLoop:
    """
    Stage-11+: Autonomous Self-Healing Loop
    """

    def __init__(
        self,
        debugger,
        test_runner=None,
        test_analyzer=None,
        regression_guard=None,
        max_iterations=3
    ):
        self.debugger = debugger
        self.test_runner = test_runner
        self.test_analyzer = test_analyzer
        self.regression_guard = regression_guard
        self.max_iterations = max(int(max_iterations), 1)

    def run(self, project_path, files=None, features=None, request_id=None):
        try:
            history = []

            for iteration in range(self.max_iterations):
                log_info(f"[SELF_HEAL] Iteration {iteration + 1}", request_id=request_id)

                # -----------------------------
                # Run Debugger (SAFE)
                # -----------------------------
                try:
                    result = self.debugger._single_pass(
                        project_path,
                        files=files,
                        features=features,
                        request_id=request_id
                    )
                except Exception as e:
                    log_error(f"[SELF_HEAL] Debugger failed → {e}", request_id=request_id)
                    result = {}

                if not isinstance(result, dict):
                    result = {}

                errors = result.get("issues", [])
                if not isinstance(errors, list):
                    errors = []

                fixes = result.get("fixes", [])
                if not isinstance(fixes, list):
                    fixes = []

                # -----------------------------
                # Apply Fixes
                # -----------------------------
                if fixes:
                    try:
                        self.debugger.apply_fixes(
                            project_path,
                            fixes,
                            request_id=request_id
                        )
                    except Exception as e:
                        log_error(f"[SELF_HEAL] Apply fixes failed → {e}", request_id=request_id)

                # -----------------------------
                # Run Tests (optional)
                # -----------------------------
                tests_failed = 0
                if self.test_runner:
                    try:
                        test_result = self.test_runner.run(project_path)

                        if (
                            isinstance(test_result, dict)
                            and test_result.get("output")
                            and self.test_analyzer
                        ):
                            failures = self.test_analyzer.analyze(
                                test_result.get("output")
                            )

                            if not isinstance(failures, list):
                                failures = []

                            tests_failed = len(failures)

                    except Exception as e:
                        log_error(f"[SELF_HEAL] Test execution failed → {e}", request_id=request_id)

                # -----------------------------
                # Build Iteration State
                # -----------------------------
                current_state = IterationState(
                    errors=errors,
                    fixes=fixes,
                    tests_failed=tests_failed
                )

                history.append(current_state)

                # -----------------------------
                # STOP: Fully Clean
                # -----------------------------
                if current_state.is_clean():
                    log_info("[SELF_HEAL] System stable (no errors)", request_id=request_id)
                    break

                # -----------------------------
                # Compare with previous iteration
                # -----------------------------
                if len(history) >= 2:
                    previous_state = history[-2]
                    comparison = current_state.compare(previous_state)

                    if not isinstance(comparison, dict):
                        comparison = {}

                    status = comparison.get("status")

                    # -------------------------
                    # Regression Guard
                    # -------------------------
                    if self.regression_guard:
                        try:
                            try:
                                prev_dict = previous_state.to_dict()
                                curr_dict = current_state.to_dict()
                            except Exception:
                                prev_dict, curr_dict = {}, {}

                            eval_result = self.regression_guard.evaluate(
                                prev_dict,
                                curr_dict
                            )

                            if not isinstance(eval_result, dict):
                                eval_result = {}

                            guard_status = eval_result.get("status")

                            if guard_status == "worse":
                                log_error("[SELF_HEAL] Regression detected → stopping", request_id=request_id)
                                break

                        except Exception as e:
                            log_error(f"[SELF_HEAL] Regression check failed → {e}", request_id=request_id)

                    # -------------------------
                    # Smart Stop Conditions
                    # -------------------------
                    if status == "worse":
                        log_error("[SELF_HEAL] System degraded → stopping", request_id=request_id)
                        break

                    if status == "no_change":
                        log_info("[SELF_HEAL] No improvement → stopping", request_id=request_id)
                        break

            # -----------------------------
            # FINAL RESULT
            # -----------------------------
            final_state = history[-1] if history else None

            return {
                "status": "completed",
                "iterations": len(history),
                "final_state": final_state.to_dict() if final_state else {},
                "history": [h.to_dict() for h in history]
            }

        except Exception as e:
            log_error(f"[SELF_HEAL] Loop failed → {e}", request_id=request_id)
            return {
                "status": "failed",
                "iterations": 0,
                "final_state": {},
                "history": []
            }
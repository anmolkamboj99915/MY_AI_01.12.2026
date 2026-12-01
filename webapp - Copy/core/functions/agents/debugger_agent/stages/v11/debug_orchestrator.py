from core.functions.logging.logger import log_info, log_error


class DebugOrchestrator:
    """
    Stage-11: Autonomous Debug Orchestrator

    Controls full debugging lifecycle
    """

    def __init__(
        self,
        debugger,
        test_runner=None,
        test_analyzer=None,
        regression_guard=None,
        max_iter=3
    ):
        self.debugger = debugger
        self.test_runner = test_runner
        self.test_analyzer = test_analyzer
        self.regression_guard = regression_guard
        self.max_iter = max_iter

    def run(self, project_path, files=None, features=None, request_id=None):
        try:
            state_history = []

            for iteration in range(self.max_iter):
                log_info(f"[ORCHESTRATOR] Iteration {iteration+1}", request_id=request_id)

                # ---- STEP 1: ANALYZE ----
                result = self.debugger.analyze(
                    project_path,
                    files=files,
                    features=features,
                    request_id=request_id
                )

                if not isinstance(result, dict):
                    result = {}

                errors = result.get("issues", [])
                if not isinstance(errors, list):
                    errors = []

                fixes = result.get("fixes", [])
                if not isinstance(fixes, list):
                    fixes = []

                current_state = {
                    "errors": errors,
                    "tests_failed": 0
                }

                # ---- STEP 2: APPLY FIXES ----
                if fixes:
                    self.debugger.apply_fixes(
                        project_path,
                        fixes,
                        request_id=request_id
                    )

                # ---- STEP 3: RUN TESTS ----
                if self.test_runner:
                    test_result = {}
                    try:
                        test_result = self.test_runner.run(project_path)
                    except Exception as e:
                        log_error(f"[ORCHESTRATOR] Test runner failed → {e}", request_id=request_id)

                    if isinstance(test_result, dict) and test_result.get("output") and self.test_analyzer:
                        failures = self.test_analyzer.analyze(test_result.get("output"))

                        if not isinstance(failures, list):
                            failures = []

                        current_state["tests_failed"] = len(failures)

                state_history.append(current_state)

                # ---- STEP 4: STOP CONDITIONS ----

                # Stable system
                if not current_state["errors"] and current_state["tests_failed"] == 0:
                    log_info("[ORCHESTRATOR] System stable", request_id=request_id)
                    break

                # Regression guard
                if len(state_history) >= 2 and self.regression_guard:
                    before = state_history[-2]
                    after = state_history[-1]

                    try:
                        evaluation = self.regression_guard.evaluate(before, after)
                    except Exception as e:
                        log_error(f"[ORCHESTRATOR] Regression check failed → {e}", request_id=request_id)
                        evaluation = {}

                    if not isinstance(evaluation, dict):
                        evaluation = {}

                    status = evaluation.get("status")

                    if status == "worse":
                        log_error("[ORCHESTRATOR] Regression detected → stopping", request_id=request_id)
                        break

                    if status == "no_change":
                        log_info("[ORCHESTRATOR] No improvement → stopping", request_id=request_id)
                        break

            return {
                "status": "completed",
                "iterations": len(state_history),
                "final_state": state_history[-1] if state_history else {}
            }

        except Exception as e:
            log_error(f"[ORCHESTRATOR] Failed → {e}", request_id=request_id)
            return {
                "status": "failed",
                "iterations": 0,
                "final_state": {}
            }
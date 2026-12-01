from core.functions.logging.logger import log_info
from .debugger_bridge import DebuggerBridge

class FeedbackLoop:
    """
    Controls retry loop between Debugger and Fixer.
    Enables:
    - multiple fix attempts
    - stopping on success
    - preventing infinite loops
    """

    MAX_ITERATIONS = 3

    def run(
        self,
        debugger_agent,
        fixer_agent,
        project_path,
        initial_input,
        project_context="",
        request_id=None
    ):
        """
        :param debugger_agent: DebuggerAgent instance
        :param fixer_agent: FixerAgent instance
        :param project_path: project root
        :param initial_input: initial codegen/debug input
        :return: final result
        """

        current_input = initial_input
        bridge = DebuggerBridge()
        history = []
        seen_states = set()

        for iteration in range(self.MAX_ITERATIONS):

            log_info(
                f"[FeedbackLoop] Iteration {iteration+1}",
                request_id=request_id
            )

            # ---------------- DEBUG ----------------
            try:
                debug_result = debugger_agent.debug(
                    project_path=project_path,
                    input_data=current_input,
                    request_id=request_id
                )
            except Exception as e:
                return {
                    "status": "error",
                    "reason": f"debugger_crash: {str(e)[:200]}",
                    "history": history
                }

            if not isinstance(debug_result, dict):
                break

            try:
                transformed = bridge.transform(debug_result)
            except Exception:
                transformed = {}
            diagnoses = transformed.get("diagnoses", [])

            state_key = str({
                "diagnoses": diagnoses,
                "failed": transformed.get("failed", [])
            })
            if state_key in seen_states:
                return {
                    "status": "stalled",
                    "iterations": iteration,
                    "history": history
                }
            seen_states.add(state_key)

            if not diagnoses:
                # no issues → success
                return {
                    "status": "success",
                    "iterations": iteration + 1,
                    "history": history
                }   

            # ---------------- FIX ----------------
            file_loader = getattr(debugger_agent, "file_loader", None)
            file_writer = getattr(debugger_agent, "file_writer", None)

            if not callable(file_loader) or not callable(file_writer):
                return {
                    "status": "error",
                    "reason": "missing_file_io",
                    "history": history
                }

            fix_result = fixer_agent.fix(
                project_path=project_path,
                diagnoses=diagnoses,
                file_loader=file_loader,
                file_writer=file_writer,
                request_id=request_id
            )
            
            if not isinstance(fix_result, dict):
                return {
                    "status": "error",
                    "reason": "invalid_fixer_output",
                    "history": history
                }

            history.append({
                "iteration": iteration + 1,
                "diagnoses": diagnoses,
                "fix_result": fix_result
            })

            failed = fix_result.get("failed") if isinstance(fix_result.get("failed"), list) else []

            # if everything fixed → success
            if not failed:
                return {
                    "status": "fixed",
                    "iterations": iteration + 1,
                    "history": history
                }

            # 🔒 feed latest fixer result into debugger (progressive loop)
            current_input = fix_result

        # ---------------- FINAL FAIL ----------------
        return {
            "status": "max_iterations_reached",
            "iterations": self.MAX_ITERATIONS,
            "history": history
        }
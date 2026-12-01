from core.functions.logging.logger import log_info


class CodegenBridge:
    """
    Connects CodeGenerator ↔ Debugger ↔ Fixer ↔ FeedbackLoop

    This is the orchestration entry for full autonomous flow.
    """

    def run(
        self,
        codegen_agent,
        debugger_agent,
        fixer_agent,
        feedback_loop,
        project_path,
        generation_input,
        project_context="",
        request_id=None
    ):
        """
        :return: final system result
        """

        log_info(
            "[CodegenBridge] Starting full pipeline",
            request_id=request_id
        )

        # ---------------- CODE GENERATION ----------------
        try:
            generated = codegen_agent.generate(
                input_data=generation_input,
                project_path=project_path,
                request_id=request_id
            )
        except Exception as e:
            return {
                "status": "generation_error",
                "reason": str(e)[:200]
            }

        if not isinstance(generated, dict):
            return {
                "status": "generation_failed"
            }

        # ---------------- FEEDBACK LOOP ----------------
        result = feedback_loop.run(
            debugger_agent=debugger_agent,
            fixer_agent=fixer_agent,
            project_path=project_path,
            initial_input=generated,
            project_context=project_context,
            request_id=request_id
        )

        # ---------------- OPTIONAL RETRY ----------------
        if not isinstance(result, dict) or (
            result.get("status") != "success" and result.get("status") != "fixed"
        ):

            log_info(
                "[CodegenBridge] Retrying generation after fixes",
                request_id=request_id
            )

            # 🔒 reuse original generation input (not loop output)
            regenerated = codegen_agent.generate(
                input_data=generation_input,
                project_path=project_path,
                request_id=request_id
            )

            return {
                "status": "retried",
                "initial": result,
                "regenerated": regenerated
            }
            
            if not isinstance(regenerated, dict):
                return {
                    "status": "retry_failed",
                    "initial": result
                }

        return {
            "status": "completed",
            "result": result
        }
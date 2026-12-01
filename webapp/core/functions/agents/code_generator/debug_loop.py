from core.functions.logging.logger import log_info, log_error


class DebugLoop:
    """
    Connects CodeGenerator with DebuggerAgent

    Handles:
    - debug → feedback → retry loop
    - bounded retries
    """

    def __init__(self, debugger, max_retries=2):
        self.debugger = debugger
        self.max_retries = max(1, int(max_retries))

    def _analyze_debugger(self, project_path, files, features=None, request_id=None):
        if not self.debugger:
            return {"issues": [], "fixes": [], "meta": {"skipped": "debugger missing"}}

        if hasattr(self.debugger, "analyze"):
            result = self.debugger.analyze(
                project_path=project_path,
                files=files,
                features=features,
                request_id=request_id
            )
            return result if isinstance(result, dict) else {"issues": [], "fixes": []}

        if hasattr(self.debugger, "analyze_project"):
            raw_errors = self.debugger.analyze_project(
                project_path,
                files or [],
                request_id=request_id
            )
            issues = raw_errors if isinstance(raw_errors, list) else []
            return {"issues": issues, "fixes": [], "meta": {"source": "analyze_project"}}

        if hasattr(self.debugger, "debug"):
            raw = self.debugger.debug(
                project_path=project_path,
                errors=[],
                project_context={"features": features or []},
                request_id=request_id
            )
            return raw if isinstance(raw, dict) else {"issues": [], "fixes": []}

        return {"issues": [], "fixes": [], "meta": {"skipped": "no debugger interface"}}

    def run(self, codegen, project_path, files, features=None, request_id=None):
        """
        Input:
            codegen → CodeGenerator instance
            files → [{"file": "..."}]

        Output:
            final_result
        """
        try:
            last_result = None
            retry_hint = ""

            for attempt in range(self.max_retries + 1):

                log_info(
                    f"[DEBUG_LOOP] Attempt {attempt+1}",
                    request_id=request_id
                )

                # ---------------- GENERATE ----------------
                # if hasattr(codegen, "generate_project"):
                #     result = codegen.generate_project(
                #         plan={"files": [f["file"] for f in files]},
                #         project_prompt="",
                #         project_context={"features": features or []},
                #         request_id=request_id,
                #         project_root=project_path
                #     )
                # else:
                #     result = {}
                
                # ❌ DO NOT CALL generate_project AGAIN (prevents recursion)
                result = last_result if last_result is not None else {}

                last_result = result

                # ---------------- DEBUG ----------------
                debug_result = self._analyze_debugger(
                    project_path=project_path,
                    files=files,
                    features=features,
                    request_id=request_id
                )

                issues = debug_result.get("issues", [])
                fixes = debug_result.get("fixes", [])

                if not issues:
                    log_info("[DEBUG_LOOP] No issues → success", request_id=request_id)
                    return result

                # ---------------- BUILD RETRY ----------------
                retry_hint = self.debugger.codegen_bridge.build_retry_hint({
                    "issues": issues,
                    "fixes": fixes
                })

                if not retry_hint:
                    log_info("[DEBUG_LOOP] No retry hint → stopping", request_id=request_id)
                    return result

                log_info(
                    f"[DEBUG_LOOP] Retrying due to {len(issues)} issues",
                    request_id=request_id
                )

            return last_result

        except Exception as e:
            log_error(f"[DEBUG_LOOP] Failed → {e}", request_id=request_id)
            return last_result

import copy

from core.functions.logging.logger import log_info, log_error
from .generation_manager import GenerationManager
from core.functions.agents.debugger_agent import DebuggerAgent
from core.functions.agents.code_generator.debug_loop import DebugLoop


class CodeGenerator:
    """
    CodeGenerator v2 (Advanced)
    """

    def __init__(self, llm, agent_bus=None):
        if not hasattr(llm, "generate"):
            raise ValueError("Invalid LLM: missing generate() method")

        self.llm = llm
        self.agent_bus = agent_bus

        self.manager = GenerationManager(llm, agent_bus)

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def generate_project(
        self,
        plan,
        project_prompt="",
        project_context=None,
        request_id=None,
        job_id=None,
        project_root=None
    ):
        try:
            if not isinstance(plan, dict):
                raise ValueError("Invalid plan")

            # ✅ FIX 1: deep copy (avoid mutation issues)
            plan = copy.deepcopy(plan)

            # ✅ FIX 2: metadata normalization (complete)
            metadata = plan.get("metadata")
            if not isinstance(metadata, dict):
                metadata = {}

            if "features" not in metadata or not isinstance(metadata["features"], list):
                metadata["features"] = []

            plan["metadata"] = metadata

            # ✅ FIX 3: validate files
            files = plan.get("files")
            if not isinstance(files, list):
                raise ValueError("Invalid plan: 'files' must be a list")

            project_context = self._safe_dict(project_context)

            log_info(
                f"[CODEGEN_V2] Starting project generation → {plan.get('project_name')}",
                request_id=request_id,
                job_id=job_id
            )

            results = self.manager.generate_project(
                plan=plan,
                project_prompt=project_prompt,
                project_context=project_context,
                request_id=request_id,
                job_id=job_id,
                project_root=project_root
            )

            if not isinstance(results, dict):
                raise ValueError("Invalid generation result")

            success = sum(1 for v in results.values() if isinstance(v, str) and v.strip())
            skipped = sum(1 for v in results.values() if v is None)
            failed = len(results) - success - skipped

            log_info(
                f"[CODEGEN_V2] Completed → Success: {success}, Failed: {failed}, Skipped: {skipped}",
                request_id=request_id,
                job_id=job_id
            )

            # -------- DEBUG LOOP INTEGRATION --------
            try:
                debugger = DebuggerAgent(llm=self.llm)
                loop = DebugLoop(debugger)

                files_for_debug = [{"file": k} for k in results.keys() if isinstance(k, str)]

                features = metadata.get("features", []) if isinstance(metadata, dict) else []

                final_result = loop.run(
                    codegen=self,
                    project_path=project_root,
                    files=files_for_debug,
                    features=features,
                    request_id=request_id
                )

                return final_result if isinstance(final_result, dict) and final_result else results

            except Exception as debug_err:
                log_error(
                    f"[CODEGEN_V2] Debug loop failed → {debug_err}",
                    request_id=request_id,
                    job_id=job_id
                )
                return results

        except Exception as e:
            log_error(
                f"[CODEGEN_V2] Project generation failed → {e}",
                request_id=request_id,
                job_id=job_id,
                exc=e
            )
            return {}

    # ----------------------------------------
    # BACKWARD COMPATIBILITY
    # ----------------------------------------

    def generate_code(
        self,
        file_path,
        project_prompt,
        project_context=None,
        request_id=None,
        job_id=None,
        project_root=None,
        plan=None
    ):
        try:
            if not file_path:
                raise ValueError("Missing file_path")

            project_context = self._safe_dict(project_context)

            # FULL PIPELINE
            if isinstance(plan, dict) and plan.get("files"):
                results = self.generate_project(
                    plan=plan,
                    project_prompt=project_prompt,
                    project_context=project_context,
                    request_id=request_id,
                    job_id=job_id,
                    project_root=project_root
                )
                return results.get(file_path, "")

            # FALLBACK MODE
            log_info(
                f"[CODEGEN_V2] Fallback → {file_path}",
                request_id=request_id,
                job_id=job_id
            )

            # ✅ FIX 4: safe feature extraction
            features = []
            if isinstance(project_context, dict):
                raw = project_context.get("features", [])
                if isinstance(raw, list):
                    features = raw

            fallback_plan = {
                "project_name": "fallback_project",
                "files": [file_path],
                "metadata": {
                    "features": features
                }
            }

            results = self.manager.generate_project(
                plan=fallback_plan,
                project_prompt=project_prompt,
                project_context=project_context,
                request_id=request_id,
                job_id=job_id,
                project_root=project_root
            )

            return results.get(file_path, "")

        except Exception as e:
            log_error(
                f"[CODEGEN_V2] generate_code failed → {file_path} → {e}",
                request_id=request_id,
                job_id=job_id,
                exc=e
            )
            return ""
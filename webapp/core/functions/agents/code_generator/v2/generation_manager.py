import os
import copy

from core.functions.logging.logger import log_info, log_error

from .file_generator import FileGenerator
from .dependency_graph import DependencyGraph

from ..collaboration import (
    DebuggerBridge,
    ReviewerBridge,
    FeedbackLoop
)

try:
    from ..intelligence.cross_project_intelligence import CrossProjectIntelligence
except Exception:
    CrossProjectIntelligence = None
try:
    from ..intelligence.feature_solution_mapper import FeatureSolutionMapper
except Exception:
    FeatureSolutionMapper = None 



class GenerationManager:
    """
    Central Orchestrator for Code Generation (v2)
    """

    def __init__(self, llm, agent_bus=None):
        self.file_generator = FileGenerator(llm)
        self.dependency_graph = DependencyGraph()

        self.debugger = DebuggerBridge(agent_bus)
        self.reviewer = ReviewerBridge(agent_bus)
        self.feedback = FeedbackLoop(self.debugger, self.reviewer)
        try:
            self.cpi = CrossProjectIntelligence() if CrossProjectIntelligence else None
        except Exception:
            self.cpi = None
            
        try:
            self.fsm = FeatureSolutionMapper() if FeatureSolutionMapper else None
        except Exception:
            self.fsm = None

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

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

            # ✅ FIX 1: deep copy
            plan = copy.deepcopy(plan)

            # ✅ FIX 2: metadata normalization (complete)
            metadata = plan.get("metadata")
            if not isinstance(metadata, dict):
                metadata = {}

            if "features" not in metadata or not isinstance(metadata["features"], list):
                metadata["features"] = []

            plan["metadata"] = metadata

            files = self._safe_list(plan.get("files"))

            if not files:
                log_error("[GEN_MANAGER] No files to generate")
                return {}

            graph = self.dependency_graph.build(files)
            ordered_files = self.dependency_graph.get_order(graph)

            # ✅ FIX 3: validate dependency output
            if not isinstance(ordered_files, list):
                raise ValueError("Invalid dependency resolution output")

            results = {}
            base_context = self._safe_dict(project_context)

            for file_path in ordered_files:
                try:
                    # ✅ FIX 4: preserve skipped files in results
                    if project_root and os.path.exists(os.path.join(project_root, file_path)):
                        results[file_path] = None
                        continue

                    deps = self.dependency_graph.get_dependencies(graph, file_path)

                    file_context = dict(base_context)
                    file_context["dependencies"] = deps

                    result = self._generate_single(
                        file_path,
                        plan,
                        project_prompt,
                        file_context,
                        request_id,
                        job_id
                    )

                    # ✅ FIX 5: safer directory handling
                    if project_root and result:
                        full_path = os.path.join(project_root, file_path)
                        dir_name = os.path.dirname(full_path)

                        if dir_name:
                            os.makedirs(dir_name, exist_ok=True)
                        else:
                            os.makedirs(project_root, exist_ok=True)

                        with open(full_path, "w", encoding="utf-8") as f:
                            f.write(result)

                    results[file_path] = result

                except Exception as e:
                    log_error(
                        f"[GEN_MANAGER] Failed → {file_path} → {e}",
                        request_id=request_id,
                        job_id=job_id
                    )
                    results[file_path] = ""

            return results

        except Exception as e:
            log_error(
                f"[GEN_MANAGER] Project generation failed → {e}",
                request_id=request_id,
                job_id=job_id
            )
            return {}

    def _generate_single(
        self,
        file_path,
        plan,
        project_prompt,
        project_context,
        request_id,
        job_id
    ):
        max_attempts = 2
        base_context = dict(project_context)
        
        # 🔥 GLOBAL INTELLIGENCE CONTEXT
        try:
            if self.cpi:
                features = plan.get("metadata", {}).get("features", [])
                global_context = self.cpi.build_global_context(features)

                if global_context:
                    project_context = dict(project_context)
                    project_context["global_intelligence"] = global_context
        except Exception as e:
            log_error(f"[GEN_MANAGER] CPI context injection failed → {e}")

        # 🔥 FEATURE → SOLUTION CONTEXT (CRITICAL UPGRADE)
        try:
            if self.fsm:
                features = plan.get("metadata", {}).get("features", [])
                solution_context = self.fsm.build_solution_context(features)

                if solution_context:
                    project_context = dict(project_context)
                    project_context["solution_intelligence"] = solution_context
        except Exception as e:
            log_error(f"[GEN_MANAGER] FSM context injection failed → {e}")
    
        for attempt in range(max_attempts):
            try:
                code = self.file_generator.generate(
                    file_path=file_path,
                    plan=plan,
                    project_prompt=project_prompt,
                    project_context=project_context,
                    request_id=request_id,
                    job_id=job_id
                )

                if not code:
                    raise ValueError("Empty generation")

                feedback = self.feedback.process(
                    file_path=file_path,
                    code=code,
                    context=project_context,
                    project_name=plan.get("project_name"),
                    features=plan.get("metadata", {}).get("features", [])
                )

                if self.feedback.should_retry(feedback):
                    if attempt < max_attempts - 1:
                        retry_hint = self.feedback.build_retry_hint(feedback)

                        # ✅ FIX 6: isolate retry context
                        retry_context = dict(project_context)  # preserve intelligence layers
                        retry_context["retry_hint"] = retry_hint
                        project_context = retry_context

                        log_info(
                            f"[GEN_MANAGER] Retrying → {file_path}",
                            request_id=request_id,
                            job_id=job_id
                        )
                        continue
                    else:
                        log_error(
                            f"[GEN_MANAGER] Final failure → {file_path}",
                            request_id=request_id,
                            job_id=job_id
                        )

                return code

            except Exception as e:
                log_error(
                    f"[GEN_MANAGER] Attempt {attempt+1} failed → {file_path} → {e}",
                    request_id=request_id,
                    job_id=job_id
                )

                if attempt == max_attempts - 1:
                    return ""

        return ""
    
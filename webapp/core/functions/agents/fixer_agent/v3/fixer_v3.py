from core.functions.logging.logger import log_info, log_error


class FixerV3:
    """
    Safe wrapper for v3 pipeline.

    Purpose:
    - integrate v3 system WITHOUT breaking existing FixerAgent
    - allow gradual rollout
    - fallback to legacy fixer on failure

    IMPORTANT:
    - NON-DESTRUCTIVE
    - OPTIONAL execution path
    """

    def __init__(
        self,
        pipeline_orchestrator,
        legacy_fixer=None,
        enabled=False,
        components=None
    ):
        """
        :param pipeline_orchestrator: PipelineOrchestrator instance
        :param legacy_fixer: existing FixerAgent instance
        :param enabled: toggle for v3 usage
        """
        self.pipeline = pipeline_orchestrator
        self.legacy = legacy_fixer
        self.enabled = enabled
        self.components = components or {}

    def fix(
        self,
        project_path,
        diagnoses,
        file_loader,
        file_writer,
        components=None,
        request_id=None
    ):
        """
        Entry point

        :param components: dict of all required v3 components
        """
        
        components = components or self.components
        
        # 🔒 normalize diagnoses input
        if isinstance(diagnoses, dict):
            diagnoses = diagnoses.get("diagnoses", [])

        if not isinstance(diagnoses, list):
            diagnoses = []
            
        # 🚫 skip empty work (prevents useless pipeline run)
        if not diagnoses:
            return {
                "fixed": [],
                "failed": [],
                "skipped": True
            }

        # 🔹 fallback if disabled
        if not self.enabled or not self.pipeline:
            if self.legacy:
                return self.legacy.fix(
                    project_path=project_path,
                    diagnoses=diagnoses,
                    file_loader=file_loader,
                    file_writer=file_writer,
                    request_id=request_id
                )
            return {"fixed": [], "failed": ["v3_disabled"]}

        try:
            log_info("[FixerV3] Running v3 pipeline", request_id=request_id)
            
            if not isinstance(components, dict):
                raise RuntimeError("[FixerV3] Invalid components: expected dict")
            
            # 🔥 strict component structure validation
            for key, value in components.items():
                if value is None:
                    continue
                
                # 🔒 only allow objects or callables (reject primitives)
                if callable(value):
                    continue

                if isinstance(value, (int, float, str, bool, list, tuple, set)):
                    raise RuntimeError(f"[FixerV3] Invalid component type: {key}")
                
            if not callable(file_loader):
                raise RuntimeError("[FixerV3] Invalid file_loader: must be callable")

            if not callable(file_writer):
                raise RuntimeError("[FixerV3] Invalid file_writer: must be callable")

            # 🔴 REQUIRED COMPONENT CHECK
            required = [
                "planner",
                "patch_engine",
                "safety_guard",
                "diff_tracker",
                "validator",
                "sandbox",
                "tester",
                "semantic",
                "adaptive_validator",
                "version_manager",
                "observability",
                "decision_engine",
                "flow_controller",
            ]

            for key in required:
                comp = components.get(key)
                if comp is None:
                    raise RuntimeError(f"[FixerV3] Missing component: {key}")

                # 🔒 minimal contract validation
                if key == "planner" and not hasattr(comp, "build"):
                    raise RuntimeError("[FixerV3] planner must implement build()")

                if key == "patch_engine" and not hasattr(comp, "apply"):
                    raise RuntimeError("[FixerV3] patch_engine must implement apply()")

                if key == "validator" and not hasattr(comp, "validate"):
                    raise RuntimeError("[FixerV3] validator must implement validate()")
    
            if not hasattr(self.pipeline, "run") or not callable(getattr(self.pipeline, "run", None)):
                raise RuntimeError("[FixerV3] Invalid pipeline: missing callable run()")
            
            # 🔥 inject required engines ONLY if missing (safe, controlled)
            if getattr(self.pipeline, "decision_engine", None) is None:
                self.pipeline.decision_engine = components["decision_engine"]

            if getattr(self.pipeline, "flow", None) is None:
                self.pipeline.flow = components["flow_controller"]

            if getattr(self.pipeline, "obs", None) is None:
                self.pipeline.obs = components["observability"]
    
            # 🔒 enforce constructor integrity (do NOT override silently)
            if not getattr(self.pipeline, "decision_engine", None):
                raise RuntimeError("[FixerV3] Pipeline missing decision_engine")

            if not getattr(self.pipeline, "flow", None):
                raise RuntimeError("[FixerV3] Pipeline missing flow_controller")

            if not getattr(self.pipeline, "obs", None):
                raise RuntimeError("[FixerV3] Pipeline missing observability")
            
            run_args = {
                "diagnoses": diagnoses,
                "project_path": project_path,
                "file_loader": file_loader,
                "file_writer": file_writer,

                # core
                "planner": components["planner"],
                "patch_engine": components["patch_engine"],
                "safety_guard": components["safety_guard"],
                "diff_tracker": components["diff_tracker"],
                "validator": components.get("validator"),
                "sandbox": components["sandbox"],
                "tester": components["tester"],
                "semantic": components["semantic"],
                "adaptive_validator": components["adaptive_validator"],
                "version_manager": components["version_manager"],
                
                # intelligence
                "root_cause_extractor": components.get("root_cause_extractor"),
                "strategy_tree": components.get("strategy_tree"),
                "confidence_engine": components.get("confidence_engine"),
                "exploration_controller": components.get("exploration_controller"),
                "reinforcement_engine": components.get("reinforcement_engine"),
                "failure_memory": components.get("failure_memory"),

                # advanced
                "error_clusterer": components.get("error_clusterer"),
                "fix_deduplicator": components.get("fix_deduplicator"),
                "context_retriever": components.get("context_retriever"),
                "parallel_simulator": components.get("parallel_simulator"),
                "dependency_graph": components.get("dependency_graph"),
                "impact_analyzer": components.get("impact_analyzer"),
                "semantic_diff_engine": components.get("semantic_diff_engine"),
                "regression_detector": components.get("regression_detector"),
                "differential_tester": components.get("differential_tester"),
                "symbol_table": components.get("symbol_table"),
                "consistency_validator": components.get("consistency_validator"),
                "contract_validator": components.get("contract_validator"),
                "pattern_generalizer": components.get("pattern_generalizer"),
                "strategy_learning_engine": components.get("strategy_learning_engine"),
                "goal_generator": components.get("goal_generator"),
                "self_improvement_loop": components.get("self_improvement_loop"),
                
                "retry_intelligence": components.get("retry_intelligence"),
                "safe_refactor_engine": components.get("safe_refactor_engine"),
                "batch_executor": components.get("batch_executor"),
                "rollback_graph": components.get("rollback_graph"),
                "refactor_planner": components.get("refactor_planner"),
                "runtime_analyzer": components.get("runtime_analyzer"),
                "smart_test_generator": components.get("smart_test_generator"),

                "request_id": request_id
            }

            # 🔥 remove None values (prevents signature crash)
            run_args = {k: v for k, v in run_args.items() if v is not None}

            result = self.pipeline.run(**run_args)
            
            

            # 🔹 fallback if pipeline fails badly
            if not isinstance(result, dict):
                raise RuntimeError("Invalid pipeline result")

            # 🔒 normalize result structure
            if "fixed" not in result:
                result["fixed"] = []

            if "failed" not in result:
                result["failed"] = []


            if not isinstance(result.get("failed"), list):
                raise RuntimeError("Invalid pipeline result")

            if not isinstance(result.get("fixed"), list):
                raise RuntimeError("Invalid pipeline result")

            if result.get("failed") and len(result.get("fixed", [])) == 0 and self.legacy:
                log_info("[FixerV3] Falling back to legacy fixer", request_id=request_id)

                # legacy_result = self.legacy.fix(
                #     project_path=project_path,
                #     diagnoses=diagnoses,
                #     file_loader=file_loader,
                #     file_writer=file_writer,
                #     request_id=request_id
                # )
                
                legacy_result = self.legacy.fix(
                    project_path=project_path,
                    diagnoses=diagnoses,
                    request_id=request_id
                )

                return {
                    "v3": result,
                    "legacy": legacy_result
                }

            return result

        except Exception as e:
            log_error(f"[FixerV3] Crash → {str(e)[:200]}", request_id=request_id)

            if self.legacy:
                # return self.legacy.fix(
                #     project_path=project_path,
                #     diagnoses=diagnoses,
                #     file_loader=file_loader,
                #     file_writer=file_writer,
                #     request_id=request_id
                # )
                
                return self.legacy.fix(
                    project_path=project_path,
                    diagnoses=diagnoses,
                    request_id=request_id
                )

            return {"fixed": [], "failed": ["v3_crash"]}
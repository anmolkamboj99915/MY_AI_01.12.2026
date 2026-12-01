from core.functions.logging.logger import log_info, log_error

# execution
from ..execution.hybrid_patch_engine import HybridPatchEngine

# utils
from ..utils.file_handler import resolve_path, read_file, write_file
from ..utils.conflict_resolver import ConflictResolver
from ..utils.diff_tracker import DiffTracker

# v1 local
from .fix_classifier import FixClassifier

# safety
from ..safety.safety_guard import SafetyGuard

# graph (was v2)
from ..graph.cross_file_propagator import CrossFilePropagator

# memory
from ..memory.memory_adapter import MemoryAdapter
from ..memory.long_horizon_memory import LongHorizonMemory

# engine (was v2)
from ..engine.strategy_engine import StrategyEngine
from ..engine.goal_planner import GoalPlanner

# intelligence (was v2)
from ..intelligence.failure_analyzer import FailureAnalyzer

# safety (was v2 runtime_sandbox)
from ..safety.runtime_sandbox import RuntimeSandbox

# validation (was v2)
from ..validation.validation_engine import ValidationEngine
from ..validation.adaptive_validator import AdaptiveValidator

# remaining v2 (KEEP — these still exist in v2 folder)
from ..v2.evolution_controller import EvolutionController
from ..v2.dependency_resolver import DependencyResolver
from ..v2.test_runner import TestRunner
from ..v2.semantic_scorer import SemanticScorer
from ..v2.test_generator import TestGenerator
from ..v2.planning_graph import PlanningGraph
from ..v2.architecture_engine import ArchitectureEngine
from ..v2.version_manager import VersionManager
from ..v2.patch_chain import PatchChain
from ..v2.cross_validator import CrossValidator
from ..v2.strategy_selector import StrategySelector


class FixerAgent:

    def __init__(self, llm):
        self.llm = llm
        self.classifier = FixClassifier()
        self.patcher = HybridPatchEngine()
        self.resolver = ConflictResolver()
        self.safety = SafetyGuard()
        self.diff = DiffTracker()
        self.propagator = CrossFilePropagator()
        self.memory_adapter = MemoryAdapter()
        self.strategy = StrategyEngine()
        self.evolution = EvolutionController()
        self.dependency = DependencyResolver()
        self.tester = TestRunner()
        self.sandbox = RuntimeSandbox()
        self.semantic = SemanticScorer()
        self.test_gen = TestGenerator()
        self.validator = ValidationEngine()
        self.adaptive_validator = AdaptiveValidator()
        self.planner = GoalPlanner()
        self.graph = PlanningGraph()
        self.long_memory = LongHorizonMemory()
        self.architecture = ArchitectureEngine()
        self.failure_analyzer = FailureAnalyzer()
        self.version = VersionManager()
        self.patch_chain = PatchChain()
        self.cross_validator = CrossValidator()
        self.strategy_selector = StrategySelector()

    def fix(
        self,
        project_path,
        diagnoses,
        project_context="",
        request_id=None
    ):

        if not isinstance(project_path, str) or not project_path:
            log_error("Invalid project_path", request_id=request_id)
            return {"fixed": [], "failed": ["INVALID_PROJECT_PATH"]}

        if not isinstance(diagnoses, dict) or "diagnoses" not in diagnoses:
            log_error("Invalid diagnoses format", request_id=request_id)
            return {"fixed": [], "failed": ["INVALID_DIAGNOSIS"]}

        diagnoses_list = diagnoses.get("diagnoses", [])
        if not isinstance(diagnoses_list, list):
            log_error("Diagnoses list invalid", request_id=request_id)
            return {"fixed": [], "failed": ["INVALID_DIAGNOSES_LIST"]}

        log_info(
            f"Fixer started → {len(diagnoses_list)} files",
            request_id=request_id
        )

        fixed_files = []
        failed_files = set()
        failure_reasons = {}
        
        # if hasattr(self.memory_adapter, "store"):
        #     self.memory_adapter.store = type(self.memory_adapter.store) (project_path)
        for item in diagnoses_list:

            max_attempts = 3
            attempt = 0

            local_failures = set()

            while attempt < max_attempts:
                attempt += 1
                
                file_path = None

                try:
                    if not isinstance(item, dict):
                        failed_files.add("invalid_item")
                        continue

                    file_path = item.get("file")
                    fixes = item.get("fixes") or []
                    error_context = item.get("errors") or ""
                    fixes = self.memory_adapter.enrich_fixes(error_context, fixes)

                    if not file_path or not isinstance(file_path, str):
                        failed_files.add("invalid_path")
                        continue

                    full_path = resolve_path(project_path, file_path)

                    if not full_path:
                        failed_files.add(file_path)
                        log_error(f"Invalid path → {file_path}", request_id=request_id)
                        continue

                    combined_failures = {
                        k: v for k, v in failure_reasons.items()
                        if k == file_path or k in local_failures
                    }
                    
                    # ---------------- CLASSIFY ----------------
                    retry_context = self.failure_analyzer.analyze(error_context, combined_failures)

                    strategy_hint = retry_context.get("strategy")

                    if strategy_hint == "syntax_priority":
                        fixes = [f for f in fixes if "syntax" in str(f).lower()] + fixes

                    elif strategy_hint == "logic_fix":
                        fixes = sorted(fixes, key=lambda x: "replace" in str(x), reverse=True)

                    elif strategy_hint == "safe_execution":
                        fixes = [f for f in fixes if "delete" not in str(f).lower()]

                    # ---------------- STRATEGY ADAPTATION ----------------
                    ranked = self.strategy.rank(fixes, {})
                    structured = self.classifier.classify_batch(ranked)

                    # ---------------- RESOLVE ----------------
                    structured = self.resolver.resolve(structured)

                    related_files = self.dependency.find_related_files(project_path, file_path)
    
                    system_plan = self.graph.build(
                        file_path,
                        related_files,
                        structured
                    )

                    # plan cross-file propagation (safe, no write yet)
                    propagation_plan = self.propagator.plan(
                        project_path,
                        file_path,
                        related_files,
                        structured
                    )

                    for node in system_plan:
                        current_file = node.get("file")
                        node_fixes = node.get("fixes") or []

                        memory_suggestions = self.long_memory.suggest(error_context)
                        node_fixes = memory_suggestions + node_fixes

                        node_full_path = resolve_path(project_path, current_file)
                        if not node_full_path:
                            continue

                        node_original_code = read_file(node_full_path, current_file, request_id)
                        if node_original_code is None:
                            continue
                        
                        if attempt == 1 and current_file not in self.version.snapshots:
                            self.version.save_snapshot(current_file, node_original_code)
                        updated_code = node_original_code

                        # ---------------- GOAL-DRIVEN MULTI-STEP ----------------
                        plan = self.planner.build_plan({
                            "fixes": node_fixes,
                            "errors": error_context
                        })

                        for step in plan:
                            step_fixes = step.get("fixes") or []

                            ranked = self.strategy.rank(step_fixes, {})
                            structured_step = self.classifier.classify_batch(ranked)
                            structured_step = self.resolver.resolve(structured_step)

                            def _executor(strategy, base_code, fixes_batch):
                                temp_code = base_code

                                for f in fixes_batch:
                                    if not self.safety.is_safe(f):
                                        continue

                                    candidate = self.patcher.apply(temp_code, f)

                                    if strategy == "minimal":
                                        if len(candidate) > len(temp_code) * 1.2:
                                            continue

                                    elif strategy == "conservative":
                                        if abs(len(candidate) - len(temp_code)) > len(temp_code) * 0.5:
                                            continue

                                    temp_code = candidate

                                return temp_code


                            for fix in structured_step:
                                if not self.safety.is_safe(fix):
                                    continue

                                before_code = updated_code

                                candidate_code = self.strategy_selector.select(
                                    updated_code,
                                    [fix],
                                    _executor
                                )

                                diff_local = self.diff.track(before_code, candidate_code)

                                if not diff_local.get("changed"):
                                    continue

                                if not self.evolution.is_safe_to_apply(diff_local):
                                    continue

                                if self.patch_chain.is_better(before_code, candidate_code):
                                    updated_code = candidate_code
                                self.memory_adapter.record(error_context, fix, diff_local)

                        # ---------------- SELF-REFINEMENT LOOP ----------------
                        for _ in range(2):
                            refactor_fixes = [
                                f for f in node_fixes
                                if isinstance(f, dict) and f.get("type") == "refactor"
                            ]

                            if not refactor_fixes:
                                break

                            for fix in refactor_fixes:
                                if not self.safety.is_safe(fix):
                                    continue

                                before_code = updated_code
                                candidate_code = self.patcher.apply(updated_code, fix)

                                diff_local = self.diff.track(before_code, candidate_code)

                                if not diff_local.get("changed"):
                                    continue

                                if not self.evolution.is_safe_to_apply(diff_local):
                                    continue

                                if self.patch_chain.is_better(before_code, candidate_code):
                                    updated_code = candidate_code

                        # ---------------- DIFF CHECK ----------------
                        diff_result = self.diff.track(node_original_code, updated_code)

                        if not diff_result.get("changed"):
                            failed_files.add(current_file)
                            local_failures.add(current_file)
                            failure_reasons[current_file] = "no_change"

                            retry_needed = True
                            break

                        # -------- SANDBOX --------
                        sandbox_result = self.sandbox.run_code(updated_code)

                        # -------- SEMANTIC --------
                        semantic_score = self.semantic.score(
                            node_original_code,
                            updated_code,
                            error_context
                        )

                        # -------- TEST RUN --------
                        test_result = self.tester.run(project_path)
                        if not isinstance(test_result, dict):
                            test_result = {"success": False}

                        # -------- FINAL VALIDATION --------
                        validation = self.validator.validate(
                            sandbox_result,
                            test_result,
                            semantic_score,
                            semantic_threshold=self.adaptive_validator.get_threshold()
                        )

                        if not validation.get("success"):
                            self.adaptive_validator.record(False, semantic_score)
                            failed_files.add(current_file)
                            local_failures.add(current_file)
                            failure_reasons[current_file] = validation.get("reason")

                            rollback_code = self.version.rollback(current_file)
                            if rollback_code:
                                write_file(node_full_path, rollback_code, current_file, request_id)

                            if attempt < max_attempts:
                                retry_needed = True
                                continue
                            else:
                                break

                        # -------- EVOLUTION SAFETY --------
                        if not self.evolution.is_safe_to_apply(diff_result):
                            self.adaptive_validator.record(False, semantic_score)
                            failed_files.add(current_file)
                            local_failures.add(current_file)
                            failure_reasons[current_file] = "unsafe_change"

                            rollback_code = self.version.rollback(current_file)
                            if rollback_code:
                                write_file(node_full_path, rollback_code, current_file, request_id)

                            if attempt < max_attempts:
                                retry_needed = True
                                continue
                            else:
                                break

                        _ = self.test_gen.generate(current_file, updated_code)

                        if self.architecture.should_refactor(diff_result, related_files):
                            log_info(
                                f"[Architecture] System-level refactor triggered → {current_file}",
                                request_id=request_id
                            )

                        strategy_hint = self.architecture.generate_strategy(error_context)

                        # ---------------- WRITE ----------------
                        success = write_file(node_full_path, updated_code, current_file, request_id)

                        if not success:
                            self.long_memory.record(error_context, strategy_hint, False)
                            self.adaptive_validator.record(False, semantic_score)
                            failed_files.add(current_file)
                            local_failures.add(current_file)
                            failure_reasons[current_file] = "write_failed"

                            rollback_code = self.version.rollback(current_file)
                            if rollback_code:
                                write_file(node_full_path, rollback_code, current_file, request_id)

                            if attempt < max_attempts:
                                continue
                            else:
                                break

                        self.long_memory.record(error_context, strategy_hint, True)

                        log_info(f"File fixed → {current_file}", request_id=request_id)
                        fixed_files.append(current_file)
                        self.adaptive_validator.record(True, semantic_score)
                        success_flag = True
                        break  # exits node loop
                    
                    if success_flag:
                        break       
                    
                    if 'current_file' in locals() and current_file in fixed_files:
                        break
                    
                    if 'current_file' not in locals() or current_file not in fixed_files:
                        pass
                    else:
                        # -------- APPLY SAFE PROPAGATION --------
                        for propagation in propagation_plan:
                            try:
                                rel_path = propagation.get("file")
                                fixes_to_apply = propagation.get("fixes")

                                full_dep_path = resolve_path(project_path, rel_path)
                                if not full_dep_path:
                                    continue

                                dep_code = read_file(full_dep_path, rel_path, request_id)
                                if dep_code is None:
                                    continue

                                structured_dep = self.classifier.classify_batch(fixes_to_apply)
                                structured_dep = self.resolver.resolve(structured_dep)

                                updated_dep = dep_code

                                for f in structured_dep:
                                    if not self.safety.is_safe(f):
                                        continue
                                    updated_dep = self.patcher.apply(updated_dep, f)

                                diff_dep = self.diff.track(dep_code, updated_dep)

                                if not diff_dep.get("changed"):
                                    continue
                                
                                if not self.evolution.is_safe_to_apply(diff_dep):
                                    continue

                                write_file(full_dep_path, updated_dep, rel_path, request_id)

                            except Exception:
                                continue

                except Exception as e:
                    log_error(
                        f"Fixer crash [{str(e)[:300]}]",
                        request_id=request_id
                    )
                    failed_files.add(file_path or "unknown")
                    continue
                
        try:
            cross_validation = self.cross_validator.validate(project_path)
            if not cross_validation.get("success"):
                log_error(
                    f"[CrossValidation] Failed → {cross_validation.get('reason')}",
                    request_id=request_id
                )
        except Exception:
            pass

        log_info(
            f"Fixer complete → Fixed: {len(fixed_files)}, Failed: {len(failed_files)}",
            request_id=request_id
        )
        
        try:
            stats = self.adaptive_validator.stats()
            log_info(f"[AdaptiveValidator] {stats}", request_id=request_id)
        except Exception:
            pass

        return {
            "fixed": fixed_files,
            "failed": list(failed_files)
        }
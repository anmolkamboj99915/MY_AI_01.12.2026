from core.functions.logging.logger import log_info, log_error

from .feedback_integrator import FeedbackIntegrator
from .project_expander import ProjectExpander
from .learning_orchestrator import LearningOrchestrator


class MultiAgentLoop:
    """
    Stage-4 Multi-Agent Loop

    Connects:
    Planner ↔ Generator ↔ Debugger ↔ Reviewer ↔ Memory ↔ Expansion

    Responsibilities:
    - Run generation loop
    - Apply feedback corrections
    - Expand project if needed
    - Learn continuously
    - Retry intelligently

    SAFE: Does not break existing generator
    """

    def __init__(self, generator=None):
        self.generator = generator

        self.feedback_integrator = FeedbackIntegrator()
        self.expander = ProjectExpander()
        self.learning = LearningOrchestrator()

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    # ---------------------------
    # CORE LOOP
    # ---------------------------

    def run(
        self,
        plan,
        project_prompt="",
        project_context=None,
        project_root=None,
        max_cycles=2,
        request_id=None,
        job_id=None
    ):
        """
        Main orchestration loop

        Flow:
        1. Expand project (if needed)
        2. Generate code
        3. Collect feedback
        4. Improve plan/context
        5. Learn
        6. Repeat (limited cycles)
        """

        if not self.generator:
            log_error("[MULTI_AGENT_LOOP] Generator missing")
            return {}

        plan = self._safe_dict(plan)
        project_context = self._safe_dict(project_context)

        final_results = {}

        try:
            for cycle in range(max_cycles):
                log_info(f"[MULTI_AGENT_LOOP] Cycle {cycle+1} started")

                # ---------------------------
                # STEP 1: EXPANSION
                # ---------------------------
                new_files = self.expander.detect_expansion(plan)

                if new_files:
                    plan = self.expander.apply_expansion(plan, new_files)
                    plan = self.expander.enhance_features(plan, new_files)

                    # learn from expansion
                    self.learning.process(
                        new_files=new_files,
                        project_name=plan.get("project_name")
                    )

                # ---------------------------
                # STEP 2: GENERATION
                # ---------------------------
                results = self.generator.generate_project(
                    plan=plan,
                    project_prompt=project_prompt,
                    project_context=project_context,
                    project_root=project_root,
                    request_id=request_id,
                    job_id=job_id
                )

                if not isinstance(results, dict):
                    log_error("[MULTI_AGENT_LOOP] Invalid generation result")
                    return {}

                final_results.update(results)

                # ---------------------------
                # STEP 3: FEEDBACK + LEARNING
                # ---------------------------
                feedback_map = {}

                for file_path, code in results.items():
                    if not code:
                        continue
                    
                    # FeedbackIntegrator expects feedback dict, not generation context
                    raw_feedback = {
                        "issues": [] if len(code) > 50 else ["generated code too short"],
                        "fixes": [],
                        "improvements": [] if "import" in code else ["missing imports"],
                        "suggestions": []
                    }

                    signals = self.feedback_integrator.extract_learning_signals(raw_feedback)

                    adjustments = self.feedback_integrator.build_plan_adjustments(signals, plan)

                    has_changes = bool(adjustments.get("fixes") or adjustments.get("enhancements"))

                    feedback = {
                        "adjustments": adjustments,
                        "retry_hint": "\n".join(adjustments.get("fixes", [])[:3]) if adjustments.get("fixes") else None,
                        "retry_required": has_changes
                    }

                    feedback_map[file_path] = feedback

                    # learning
                    self.learning.process(
                        feedback=raw_feedback,
                        file_path=file_path,
                        code=code,
                        project_name=plan.get("project_name")
                    )
                all_adjustments = []

                for fb in feedback_map.values():
                    if isinstance(fb, dict):
                        adj = fb.get("adjustments")
                        if isinstance(adj, dict):
                            all_adjustments.append(adj)

                # merge adjustments once
                for adj in all_adjustments:
                    if not isinstance(adj, dict):
                        continue

                    if not adj.get("enhancements") and not adj.get("fixes"):
                        continue

                    plan = self.feedback_integrator.apply_adjustments(plan, adj)

                # ---------------------------
                # STEP 4: PLAN IMPROVEMENT
                # ---------------------------
                retry_needed = False

                for file_path, feedback in feedback_map.items():
                    if not isinstance(feedback, dict):
                        continue

                    if isinstance(feedback, dict) and feedback.get("retry_required"):
                        retry_needed = True

                        retry_hint = feedback.get("retry_hint") if isinstance(feedback, dict) else None

                        # inject retry hint into context
                        if retry_hint:
                            project_context = dict(project_context)  # isolate
                            project_context["retry_hint"] = retry_hint

                # ---------------------------
                # STOP CONDITION
                # ---------------------------
                if not retry_needed:
                    log_info("[MULTI_AGENT_LOOP] No retry needed → stopping early")
                    break

                log_info("[MULTI_AGENT_LOOP] Retrying with improved context")

            return final_results

        except Exception as e:
            log_error(f"[MULTI_AGENT_LOOP] Run failed → {e}")
            return final_results

    # ---------------------------
    # SINGLE FILE LOOP (LIGHTWEIGHT)
    # ---------------------------

    def run_single(
        self,
        file_path,
        plan,
        project_prompt="",
        project_context=None,
        project_root=None,
        request_id=None,
        job_id=None
    ):
        """
        Lightweight loop for single file generation
        """

        if not self.generator:
            log_error("[MULTI_AGENT_LOOP] Generator missing")
            return ""

        plan = self._safe_dict(plan)
        project_context = self._safe_dict(project_context)

        try:
            results = self.run(
                plan={
                    "project_name": plan.get("project_name", "single_file_project"),
                    "files": [file_path],
                    "metadata": plan.get("metadata", {})
                },
                project_prompt=project_prompt,
                project_context=project_context,
                project_root=project_root,
                max_cycles=2,
                request_id=request_id,
                job_id=job_id
            )

            return results.get(file_path, "")

        except Exception as e:
            log_error(f"[MULTI_AGENT_LOOP] run_single failed → {e}")
            return ""
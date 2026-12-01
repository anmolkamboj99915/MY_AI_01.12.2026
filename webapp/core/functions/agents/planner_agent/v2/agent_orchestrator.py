import json

from core.functions.logging.logger import log_info, log_error
from .feedback_processor import process_reviewer_feedback, process_debugger_feedback
from .mistake_injector import inject_mistakes_into_prompt
from .task_decomposer import decompose_project
from .specialized.api_planner import enhance_api_plan
from .specialized.frontend_planner import enhance_frontend_plan


class AgentOrchestrator:

    def __init__(self, planner, knowledge_agent=None, reviewer_agent=None, debugger_agent=None):
        self.planner = planner
        self.knowledge_agent = knowledge_agent
        self.reviewer_agent = reviewer_agent
        self.debugger_agent = debugger_agent

    def execute(self, user_prompt):

        log_info("[Orchestrator] Starting execution")

        if not isinstance(user_prompt, str):
            user_prompt = str(user_prompt or "")
        user_prompt = user_prompt.strip()

        knowledge_context = ""

        try:
            if self.knowledge_agent:
                getter = getattr(self.knowledge_agent, "get_relevant_knowledge", None)
                if callable(getter):
                    knowledge_context = getter(user_prompt) or ""
                    knowledge_context = str(knowledge_context)[:2000]
                    log_info("[Orchestrator] Knowledge fetched")
                else:
                    log_info("[Orchestrator] Knowledge method not found, skipping")
        except Exception as e:
            log_error(f"[Orchestrator] Knowledge failed → {e}")

        enriched_prompt = f"USER REQUEST:\n{user_prompt}\n\nKNOWLEDGE:\n{knowledge_context}"

        try:
            tasks = decompose_project(user_prompt) or []
            if not isinstance(tasks, list):
                tasks = [str(tasks)]
            tasks = [str(t).strip() for t in tasks if str(t).strip()]
        except Exception as e:
            log_error(f"[Orchestrator] Task decomposition failed → {e}")
            tasks = []

        task_context = "\n".join(tasks[:50])
        enriched_prompt += f"\nTASK BREAKDOWN:\n{task_context}"

        try:
            final_prompt = inject_mistakes_into_prompt(enriched_prompt)
            plan = self.planner.create_plan(final_prompt)

            if not isinstance(plan, dict) or not plan:
                log_error("[Orchestrator] Invalid or empty plan returned")
                raise ValueError("Planner returned invalid structure")

            log_info("[Orchestrator] Plan generated")

        except Exception as e:
            log_error(f"[Orchestrator] Planner failed → {e}")
            raise

        # ALWAYS apply enhancements
        plan = enhance_api_plan(plan)
        plan = enhance_frontend_plan(plan)

        try:
            if self.reviewer_agent:
                review_fn = getattr(self.reviewer_agent, "review", None)

                if callable(review_fn):
                    review = review_fn(plan)                
                else:
                    log_info("[Orchestrator] Reviewer method not found, skipping")
                    review = None
                    
                review_callable = review_fn if callable(review_fn) else None

                if isinstance(review, dict):
                    process_reviewer_feedback(review, user_prompt)

                    issues = review.get("issues", [])

                    for _ in range(2):

                        if not isinstance(issues, list) or not issues:
                            break

                        issues_text = "\n".join(str(i).strip() for i in issues if str(i).strip())

                        if not issues_text:
                            break

                        log_info("[Orchestrator] Issues found, refining plan")

                        try:
                            safe_plan = json.dumps(plan)
                        except Exception:
                            safe_plan = json.dumps(plan, default=lambda x: None)

                        refinement_prompt = (
                            f"Fix these issues:\n{issues_text}\n\n"
                            f"Original Plan:\n{safe_plan[:4000]}\n\n"
                            f"USER REQUEST:\n{user_prompt}\n\n"
                            f"KNOWLEDGE:\n{knowledge_context}\n\n"
                            f"TASK BREAKDOWN:\n{task_context}"
                        )

                        refinement_prompt = inject_mistakes_into_prompt(refinement_prompt)
                        try:
                            refined_plan = self.planner.create_plan(refinement_prompt)
                            
                            if not refined_plan or not isinstance(refined_plan, dict):
                                log_error("[Orchestrator] Refinement returned invalid plan")
                                break

                            for k, v in refined_plan.items():
                                if v is None:
                                    continue

                                if isinstance(v, dict) and isinstance(plan.get(k), dict):
                                    plan[k].update(v)
                                else:
                                    plan[k] = v

                            # re-apply enhancements
                            plan = enhance_api_plan(plan)
                            plan = enhance_frontend_plan(plan)

                            # 🔥 RE-RUN REVIEW
                            review = review_callable(plan) if review_callable else None
                            if not isinstance(review, dict):
                                break

                            issues = review.get("issues", [])

                            if not isinstance(issues, list) or not issues:
                                break

                            issues_text = "\n".join(str(i).strip() for i in issues if str(i).strip())

                            if not issues_text:
                                break

                        except Exception as e:
                            log_error(f"[Orchestrator] Refinement failed → {e}")
                            break

                elif review is not None:
                    log_error("[Orchestrator] Invalid review format")

        except Exception as e:
            log_error(f"[Orchestrator] Reviewer failed → {e}")

        try:
            if self.debugger_agent:
                debug_fn = getattr(self.debugger_agent, "analyze", None)

                if callable(debug_fn):
                    debug_result = debug_fn(plan)

                    # FIX: preserve old behavior (process if not None)
                    if debug_result is not None:
                        process_debugger_feedback(debug_result, plan)
                        
                        if not isinstance(plan, dict) or not plan:
                            log_error("[Orchestrator] Plan corrupted after debugger")
                            raise ValueError("Debugger corrupted plan")

                    if isinstance(debug_result, dict) and debug_result.get("errors"):
                        log_info("[Orchestrator] Debug issues found")

                else:
                    log_info("[Orchestrator] Debugger method not found, skipping")

        except Exception as e:
            log_error(f"[Orchestrator] Debugger failed → {e}")

        try:
            from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import store_pattern

            if isinstance(plan, dict):
                metadata = plan.get("metadata", {})
                if not isinstance(metadata, dict):
                    metadata = {}

                features = metadata.get("features", [])
                if not isinstance(features, list):
                    features = []

                project_type = metadata.get("type") or "unknown"

                store_pattern({
                    "project_name": plan.get("project_name"),
                    "features": features,
                    "type": project_type
                })

        except Exception as e:
            log_error(f"[Orchestrator] Learning failed → {e}")

        if not isinstance(plan, dict) or not plan:
            log_error("[Orchestrator] Final plan invalid before return")
            raise ValueError("Final plan is empty")

        return plan
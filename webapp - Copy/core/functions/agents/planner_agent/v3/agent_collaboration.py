import copy

from threading import Lock
from core.functions.logging.logger import log_info, log_error

from core.functions.memory.planner_agent_memory.agents.agent_bus import AgentBus
from core.functions.memory.planner_agent_memory.agents.backend_agent import BackendAgent
from core.functions.memory.planner_agent_memory.agents.frontend_agent import FrontendAgent
from core.functions.memory.planner_agent_memory.agents.ai_agent import AIAgent
from core.functions.memory.planner_agent_memory.agents.infra_agent import InfraAgent


class AgentCollaboration:
    
    _shared_bus = None 
    _init_lock = Lock()
    
    def __init__(self):
        with AgentCollaboration._init_lock:
            if AgentCollaboration._shared_bus is None:
                AgentCollaboration._shared_bus = AgentBus()
                self.bus = AgentCollaboration._shared_bus
                self._register_agents()
            else:
                self.bus = AgentCollaboration._shared_bus

    # ---------------------------
    # REGISTER ALL AGENTS
    # ---------------------------
    
    # NOTE:
    # Agents receive shared bus reference.
    # They MUST NOT recursively call bus.collaborate()/call() without guard,
    # otherwise infinite collaboration loops can occur.

    def _register_agents(self):
        success_count = 0

        try:
            try:
                self.bus.register("backend_agent", BackendAgent(self.bus))
                success_count += 1
            except Exception as e:
                log_error(f"[COLLAB] BackendAgent failed → {e}")

            try:
                self.bus.register("frontend_agent", FrontendAgent(self.bus))
                success_count += 1
            except Exception as e:
                log_error(f"[COLLAB] FrontendAgent failed → {e}")

            try:
                self.bus.register("ai_agent", AIAgent(self.bus))
                success_count += 1
            except Exception as e:
                log_error(f"[COLLAB] AIAgent failed → {e}")

            try:
                self.bus.register("infra_agent", InfraAgent(self.bus))
                success_count += 1
            except Exception as e:
                log_error(f"[COLLAB] InfraAgent failed → {e}")

            if success_count > 0:
                log_info(f"[COLLAB] Agents registered → {success_count} active")
            else:
                log_error("[COLLAB] No agents registered")

        except Exception as e:
            log_error(f"[COLLAB] Registration failed → {e}")
            
    
    def _normalize_agent_name(self, name):
        try:
            return str(name or "").lower().replace("-", "_").replace(" ", "_").strip()
        except Exception:
            return ""

    # ---------------------------
    # COLLECT INSIGHTS
    # ---------------------------

    def gather_insights(self, context):
        
        try:
            deepcopy = copy.deepcopy
            if not isinstance(context, dict):
                return {}

            context = context if isinstance(context, dict) else {}
            # --- isolate base context (prevents mutation bleed) ---
            base_context = copy.deepcopy(context)
            context = {
                **base_context,
                "goal": str(base_context.get("goal", "")).strip(),
                "tasks": base_context.get("tasks") if isinstance(base_context.get("tasks"), list) else [],
                "features": base_context.get("features") if isinstance(base_context.get("features"), list) else [],
                "type": str(base_context.get("type", "")).strip(),
            }
            
            responses = {}
            try:
                # -------- SAFE MULTI-AGENT EXECUTION --------

                if hasattr(self.bus, "get_registered_agents") and hasattr(self.bus, "call"):
                    agent_list = self.bus.get_registered_agents()

                    try:
                        agent_list = list(agent_list)
                    except Exception:
                        agent_list = []

                    for agent_name in agent_list:
                        safe_name = self._normalize_agent_name(agent_name)
                        if not safe_name:
                            continue
                        try:
                            result = self.bus.call(safe_name, deepcopy(context))
                            if result is not None:
                                try:
                                    clean = result.strip() if isinstance(result, str) else str(result).strip()
                                except Exception:
                                    clean = ""

                                if clean:

                                    if safe_name in responses:
                                        responses[safe_name] += "\n\n" + clean
                                    else:
                                        responses[safe_name] = clean
                        except Exception as e:
                            log_error(f"[COLLAB] {safe_name} failed → {e}")
                else:
                    # fallback to legacy behavior
                    try:
                        raw = self.bus.collaborate(context)

                        # -------- NORMALIZE RESPONSES --------
                        responses = {}

                        if isinstance(raw, dict):
                            for k, v in raw.items():
                                try:
                                    if isinstance(v, str):
                                        v_clean = v.strip()
                                    elif v is not None:
                                        v_clean = str(v).strip()
                                    else:
                                        continue

                                    if v_clean:
                                        safe_name = self._normalize_agent_name(k)
                                        if safe_name in responses:
                                            responses[safe_name] += "\n\n" + v_clean
                                        else:
                                            responses[safe_name] = v_clean

                                except Exception:
                                    continue
                    except Exception as e:
                        log_error(f"[COLLAB] Bus collaboration failed → {e}")
                        responses = {"system": f"collaboration_failed: {str(e)}"}
            except Exception as e:
                log_error(f"[COLLAB] Bus collaboration failed → {e}")
                responses = {"system": f"collaboration_failed: {str(e)}"}

            return responses if isinstance(responses, dict) else {}

        except Exception as e:
            log_error(f"[COLLAB] Insight gathering failed → {e}")
            return {}

    # ---------------------------
    # ENHANCE PROMPT
    # ---------------------------

    def enhance_prompt(self, base_prompt, context):
        try:
            # FIX: preserve old fallback behavior
            if not isinstance(base_prompt, str):
                try:
                    base_prompt = str(base_prompt)
                except Exception:
                    base_prompt = ""

            insights = self.gather_insights(context)

            if not insights:
                return base_prompt + "\n\n[WARNING]: No agent insights available. Improve reasoning depth, add missing steps, and increase technical detail."

            parts = []

            seen = set()
            priority_order = []
            for a in ["backend_agent", "frontend_agent", "ai_agent", "infra_agent"]:
                norm = self._normalize_agent_name(a)
                if norm and norm not in seen:
                    seen.add(norm)
                    priority_order.append(norm)

            for agent in priority_order:
                response = insights.get(agent)
                if not isinstance(response, str):
                    continue

                response = response.strip()
                if not response:
                    continue

                if len(response) > 1000:
                    response = response[:1000].rsplit("\n", 1)[0]

                # safer agent name
                try:
                    agent_name = str(agent).replace("_", " ").upper()
                except Exception:
                    agent_name = "UNKNOWN"

                parts.append(f"[{agent_name} INSIGHT]:\n{response}")

            # -------- INCLUDE NON-PRIORITY AGENTS --------

            for agent, response in insights.items():
                if agent in priority_order:
                    continue

                if not isinstance(response, str):
                    continue

                response = response.strip()
                if not response:
                    continue

                if len(response) > 1000:
                    response = response[:1000].rsplit("\n", 1)[0]

                try:
                    agent_name = str(agent).replace("_", " ").upper()
                except Exception:
                    agent_name = "UNKNOWN"

                parts.append(f"[{agent_name} INSIGHT]:\n{response}")
    
            if not parts:
                return base_prompt

            # FIX: avoid cutting mid-entry
            insight_text = "\n\n".join(parts)
            if len(insight_text) > 4000:
                insight_text = insight_text[:4000].rsplit("\n", 1)[0]

            enhanced = (
                f"{base_prompt}\n\n"
                f"### IMPORTANT SYSTEM INSIGHTS (USE THESE):\n{insight_text}"
            )

            return enhanced.strip()

        except Exception as e:
            log_error(f"[COLLAB] Prompt enhancement failed → {e}")
            return base_prompt
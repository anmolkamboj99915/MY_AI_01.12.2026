import threading
import copy
from core.functions.logging.logger import log_info, log_error


class AgentBus:

    def __init__(self):
        self.agents = {}
        self._lock = threading.Lock()

    # ---------------------------
    # INTERNAL NORMALIZER
    # ---------------------------

    def _normalize(self, name):
        if not isinstance(name, str):
            return None

        name = name.strip().lower()
        return name if name else None

    # ---------------------------
    # REGISTER AGENT
    # ---------------------------

    def register(self, name, agent):
        name = self._normalize(name)

        if not name:
            log_error(f"[AGENT_BUS] Invalid agent name during register → {name}")
            return

        with self._lock:
            self.agents[name] = agent

        log_info(f"[AGENT_BUS] Registered → {name}")

    # ---------------------------
    # GET AGENT
    # ---------------------------

    def get(self, name):
        name = self._normalize(name)

        if not name:
            return None

        # -------- MINIMAL LOCK READ --------
        with self._lock:
            agent = self.agents.get(name)

        return agent

    # ---------------------------
    # SEND MESSAGE (DIRECT)
    # ---------------------------

    def send(self, target, message, context=None):
        try:
            target = self._normalize(target)

            if not target:
                log_error(f"[AGENT_BUS] Invalid target → {target}")
                return None

            agent = self.get(target)

            if not agent:
                log_error(f"[AGENT_BUS] Agent not found → {target}")
                return None

            handler = getattr(agent, "handle", None)

            if callable(handler):
                try:
                    safe_context = copy.deepcopy(context) if isinstance(context, dict) else context
                    return handler(message, safe_context)
                except Exception as e:
                    log_error(f"[AGENT_BUS] Handler failed → {target} → {e}")
                    return None

            log_error(f"[AGENT_BUS] Agent has no callable handle() → {target}")
            return None

        except Exception as e:
            log_error(f"[AGENT_BUS] Send failed → {e}")
            return None

    # ---------------------------
    # BROADCAST MESSAGE
    # ---------------------------

    def broadcast(self, message, context=None):
        responses = {}

        try:
            with self._lock:
                items = list(self.agents.items())

            for name, agent in items:
                try:
                    handler = getattr(agent, "handle", None)

                    if callable(handler):
                        safe_context = copy.deepcopy(context) if isinstance(context, dict) else context
                        responses[name] = handler(message, safe_context)

                except Exception as e:
                    log_error(f"[AGENT_BUS] Broadcast error → {name} → {e}")

            return responses

        except Exception as e:
            log_error(f"[AGENT_BUS] Broadcast failed → {e}")
            return {}

    # ---------------------------
    # COLLABORATIVE QUERY
    # ---------------------------

    def collaborate(self, context):
        """
        Planner uses this to gather insights
        """

        try:
            responses = {}

            default_queries = {
                "backend_agent": "What backend risks or improvements exist?",
                "frontend_agent": "What UI/UX improvements are needed?",
                "ai_agent": "What AI enhancements can be added?",
                "infra_agent": "What scalability or infra issues exist?"
            }

            with self._lock:
                agent_names = list(self.agents.keys())

            for name in agent_names:
                normalized = self._normalize(name)
                if not normalized:
                    continue

                question = default_queries.get(
                    normalized,
                    "What insights or improvements can you provide for this project?"
                )

                response = self.send(normalized, question, context)
                responses[normalized] = response

            log_info("[AGENT_BUS] Collaboration complete")

            return responses

        except Exception as e:
            log_error(f"[AGENT_BUS] Collaboration failed → {e}")
            return {}
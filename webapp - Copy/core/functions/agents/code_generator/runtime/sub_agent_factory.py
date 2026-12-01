from core.functions.logging.logger import log_info, log_error


class SubAgentFactory:
    """
    Stage-16: Sub-Agent Factory

    PURPOSE:
    - Create specialized agents dynamically
    - Provide task-specific intelligence modules
    - Enable scalable expertise

    DESIGN:
    - Stateless agents (lightweight)
    - No threading / no persistence
    - Pure functional behavior
    """

    def __init__(self):
        self._registry = {
            "code": lambda: CodeExpertAgent(),
            "debug": lambda: DebugExpertAgent(),
            "architecture": lambda: ArchitectureAgent(),
            "optimization": lambda: OptimizationAgent(),
            "learning": lambda: LearningAgent(),
        }

    # -----------------------------
    # CREATE AGENT
    # -----------------------------

    def create(self, agent_type):
        try:
            agent_type = str(agent_type).lower().strip()

            cls = self._registry.get(agent_type)

            if not cls:
                log_info(f"[SUB_AGENT] Unknown type → {agent_type}")
                return None

            if not callable(cls):
                return None

            try:
                return cls()
            except Exception as e:
                log_error(f"[SUB_AGENT] Instantiation failed → {agent_type} → {e}")
                return None

        except Exception as e:
            log_error(f"[SUB_AGENT] Create failed → {e}")
            return None

    # -----------------------------
    # LIST AVAILABLE
    # -----------------------------

    def available_agents(self):
        try:
            return list(self._registry.keys())
        except Exception:
            return []


# =========================================================
# 🔥 SUB-AGENTS (LIGHTWEIGHT INTELLIGENCE MODULES)
# =========================================================

class CodeExpertAgent:
    def process(self, task):
        try:
            return {
                "agent": "code",
                "action": "enhance_code_quality",
                "hint": "Ensure clean structure, modular design, and readability"
            }
        except Exception:
            return {}


class DebugExpertAgent:
    def process(self, task):
        try:
            return {
                "agent": "debug",
                "action": "analyze_errors",
                "hint": "Check edge cases, null safety, and exception handling"
            }
        except Exception:
            return {}


class ArchitectureAgent:
    def process(self, task):
        try:
            return {
                "agent": "architecture",
                "action": "improve_structure",
                "hint": "Ensure separation of concerns and scalable design"
            }
        except Exception:
            return {}


class OptimizationAgent:
    def process(self, task):
        try:
            return {
                "agent": "optimization",
                "action": "improve_performance",
                "hint": "Reduce redundancy, optimize loops, and improve efficiency"
            }
        except Exception:
            return {}


class LearningAgent:
    def process(self, task):
        try:
            return {
                "agent": "learning",
                "action": "extract_patterns",
                "hint": "Identify reusable patterns and avoid repeated mistakes"
            }
        except Exception:
            return {}
        
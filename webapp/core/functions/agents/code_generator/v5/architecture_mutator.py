from core.functions.logging.logger import log_info, log_error
import time

class ArchitectureMutator:
    """
    ARCHITECTURE MUTATION ENGINE

    PURPOSE:
    - Analyze system behavior
    - Suggest structural improvements
    - Enable self-evolving architecture

    OUTPUT:
    {
        "mutations": [
            {
                "type": "add|remove|modify",
                "target": str,
                "reason": str,
                "priority": float
            }
        ]
    }
    """

    def mutate(self, signals=None, system_state=None):
        try:
            signals = signals if isinstance(signals, dict) else {}
            system_state = system_state if isinstance(system_state, dict) else {}

            mutations = []

            # -------------------------
            # HIGH FAILURE → ADD DEBUGGING LAYER
            # -------------------------
            if signals.get("risk_detected"):
                mutations.append({
                    "type": "add",
                    "target": "debug_layer",
                    "reason": "high risk detected from global mistakes",
                    "priority": 2.5,
                    "source": "architecture_mutator",
                    "timestamp": time.time()
                })

            # -------------------------
            # STAGNATION → ADD EXPLORATION MODULE
            # -------------------------
            if not signals.get("has_strong_patterns") and signals.get("pattern_count", 0) < 2:
                mutations.append({
                    "type": "add",
                    "target": "exploration_engine",
                    "reason": "lack of strong patterns (possible stagnation)",
                    "priority": 2.0,
                    "source": "architecture_mutator",
                    "timestamp": time.time()
                })

            # -------------------------
            # TOO MANY BUGS → REFACTOR CORE
            # -------------------------
            if signals.get("mistake_count", 0) > 5:
                mutations.append({
                    "type": "modify",
                    "target": "core_modules",
                    "reason": "high mistake density",
                    "priority": 2.8,
                    "source": "architecture_mutator",
                    "timestamp": time.time()
                })

            # -------------------------
            # LOW PERFORMANCE → OPTIMIZE PIPELINE
            # -------------------------
            if signals.get("pattern_count", 0) == 0 and signals.get("mistake_count", 0) > 3:
                mutations.append({
                    "type": "modify",
                    "target": "execution_pipeline",
                    "reason": "low efficiency (no patterns, high mistakes)",
                    "priority": 2.2,
                    "source": "architecture_mutator",
                    "timestamp": time.time()
                })

            # -------------------------
            # REDUNDANT MODULE DETECTION
            # -------------------------
            if system_state.get("redundant_modules"):
                mutations.append({
                    "type": "remove",
                    "target": "redundant_modules",
                    "reason": "duplicate logic detected",
                    "priority": 1.8,
                    "source": "architecture_mutator",
                    "timestamp": time.time()
                })

            # Sort by priority
            mutations = sorted(mutations, key=lambda x: x["priority"], reverse=True)

            log_info(f"[ARCH_MUTATOR] Generated {len(mutations)} mutations")

            return {"mutations": mutations}

        except Exception as e:
            log_error(f"[ARCH_MUTATOR] Failed → {e}")
            return {"mutations": []}
from core.functions.logging.logger import log_info, log_error


class ProjectEvolver:
    """
    PROJECT EVOLVER

    PURPOSE:
    - Decide when system should evolve
    - Combine signals, structure, and strategy
    - Output high-level evolution actions
    """

    def evolve(self, signals=None, graph_data=None, strategy=None):
        try:
            signals = signals if isinstance(signals, dict) else {}
            graph_data = graph_data if isinstance(graph_data, dict) else {}
            strategy = strategy if isinstance(strategy, dict) else {}

            actions = []

            # -------------------------
            # FAILURE-DRIVEN EVOLUTION
            # -------------------------
            if signals.get("high_failure"):
                actions.append({
                    "type": "architecture",
                    "target": "stability_improvement",
                    "reason": "high failure rate",
                    "priority": 3.0
                })

            # -------------------------
            # STAGNATION → EXPLORATION
            # -------------------------
            if signals.get("stagnation"):
                actions.append({
                    "type": "strategy",
                    "target": "exploration_mode",
                    "reason": "system stagnation",
                    "priority": 2.5
                })

            # -------------------------
            # GRAPH WEAKNESS → REFACTOR
            # -------------------------
            if graph_data.get("weak_links"):
                actions.append({
                    "type": "architecture",
                    "target": "refactor_weak_links",
                    "reason": "weak connections detected",
                    "priority": 2.7
                })

            # -------------------------
            # CRITICAL NODE OVERLOAD
            # -------------------------
            critical_nodes = graph_data.get("critical_nodes")

            if isinstance(critical_nodes, (list, tuple, set)) and len(critical_nodes) > 5:
                actions.append({
                    "type": "architecture",
                    "target": "distribute_load",
                    "reason": "too many critical nodes",
                    "priority": 2.2
                })

            # -------------------------
            # STRATEGY FEEDBACK
            # -------------------------
            if strategy.get("confidence", 0) < 0.3:
                actions.append({
                    "type": "strategy",
                    "target": "recalibrate_learning",
                    "reason": "low strategy confidence",
                    "priority": 2.0
                })

            evolve_flag = len(actions) > 0

            # sort by priority
            actions = sorted(actions, key=lambda x: x["priority"], reverse=True)

            log_info(f"[PROJECT_EVOLVER] Evolve={evolve_flag} Actions={len(actions)}")

            return {
                "evolve": evolve_flag,
                "actions": actions
            }

        except Exception as e:
            log_error(f"[PROJECT_EVOLVER] Failed → {e}")
            return {
                "evolve": False,
                "actions": []
            }
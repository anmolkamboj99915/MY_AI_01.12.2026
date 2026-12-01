class DecisionEngine:
    """
    Central decision layer before execution.
    """

    def decide(
        self,
        fixes,
        error_context,
        root_cause_extractor=None,
        strategy_tree=None,
        confidence_engine=None,
        exploration_controller=None,
        reinforcement_engine=None,
        failure_memory=None,
        memory_adapter=None  # 🔥 FIX 1 — added
    ):

        if not isinstance(fixes, list):
            fixes = []

        fixes = [f for f in fixes if isinstance(f, (str, dict))]
        error_context = str(error_context or "")

        try:
            # 🔹 1. Root cause
            root_cause = {}
            if root_cause_extractor and hasattr(root_cause_extractor, "extract"):
                try:
                    root_cause = root_cause_extractor.extract(error_context)
                except Exception:
                    root_cause = {}

            # 🔹 2. Strategy selection
            strategies = ["generic_fix"]
            if strategy_tree and hasattr(strategy_tree, "decide") and hasattr(strategy_tree, "expand"):
                try:
                    base = strategy_tree.decide(root_cause)
                    expanded = strategy_tree.expand(base)
                    strategies = expanded if isinstance(expanded, list) else ["generic_fix"]
                except Exception:
                    strategies = ["generic_fix"]

            # 🔹 3. Remove known failed fixes (FIXED SOURCE)
            if memory_adapter and hasattr(memory_adapter, "memory"):
                try:
                    failed = set(memory_adapter.memory.get_failed_fixes(error_context))
                    fixes = [f for f in fixes if str(f) not in failed]
                except Exception:
                    pass
            elif failure_memory and hasattr(failure_memory, "get_failed_fixes"):
                try:
                    failed = set(failure_memory.get_failed_fixes(error_context))
                    fixes = [f for f in fixes if str(f) not in failed]
                except Exception:
                    pass

            # 🔹 4. Confidence scoring (FIXED MEMORY INJECTION)
            scored = []
            if confidence_engine and hasattr(confidence_engine, "score"):
                try:
                    for f in fixes:
                        score = confidence_engine.score(f, error_context, memory_adapter)
                        scored.append((f, score))
                except Exception:
                    scored = [(f, 0) for f in fixes]
            else:
                scored = [(f, 0) for f in fixes]

            # 🔹 5. Reinforcement ranking (STABLE KEY)
            if reinforcement_engine:
                try:
                    safe_scored = []
                    for f, s in scored:
                        try:
                            bonus = 0
                            if hasattr(reinforcement_engine, "get_score"):
                                bonus = reinforcement_engine.get_score(str(f))  # 🔥 FIX
                            safe_scored.append((f, s + bonus))
                        except Exception:
                            safe_scored.append((f, s))
                    scored = safe_scored
                except Exception:
                    pass

            scored.sort(key=lambda x: x[1], reverse=True)
            fixes = [f for f, _ in scored if f is not None]

            # 🔹 6. Exploration vs exploitation (FIXED BUG)
            explore = False
            exploit, explore_pool = fixes, []

            if exploration_controller and hasattr(exploration_controller, "should_explore"):
                try:
                    explore = exploration_controller.should_explore()

                    result = None  # 🔥 FIX

                    if hasattr(exploration_controller, "split"):
                        try:
                            result = exploration_controller.split(fixes)
                        except Exception:
                            result = None

                    if isinstance(result, tuple) and len(result) == 2:
                        exploit, explore_pool = result

                except Exception:
                    pass

            selected_fixes = explore_pool if explore and explore_pool else exploit

            if not isinstance(selected_fixes, list):
                selected_fixes = fixes if isinstance(fixes, list) else []

            if not selected_fixes:
                selected_fixes = fixes if fixes else []

            if not isinstance(strategies, list):
                strategies = ["generic_fix"]

            return {
                "root_cause": root_cause,
                "strategies": strategies,
                "selected_fixes": selected_fixes,
                "all_fixes": fixes,
                "mode": "explore" if explore else "exploit"
            }

        except Exception:
            return {
                "root_cause": {},
                "strategies": ["generic_fix"],
                "selected_fixes": fixes,
                "all_fixes": fixes,
                "mode": "fallback"
            }
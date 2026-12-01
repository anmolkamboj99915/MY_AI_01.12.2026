class DecisionEngine:
    """
    Central decision layer before execution.
    """

    def __init__(self, confidence_engine=None, strategy_learning_engine=None):
        self.confidence_engine = confidence_engine
        self.strategy_learning_engine = strategy_learning_engine

    def decide(
        self,
        fixes,
        error_context,
        root_cause_extractor=None,
        strategy_tree=None,
        confidence_engine=None,
        exploration_controller=None,
        reinforcement_engine=None,
        failure_memory=None
    ):
        if not isinstance(fixes, list):
            fixes = []

        # 🔒 preserve original for compatibility
        original_fixes = fixes[:]

        # 🔒 normalize fixes
        normalized = []
        for f in fixes:
            if isinstance(f, str):
                normalized.append({
                    "type": "replace_code",
                    "content": f,
                    "__raw__": f  # preserve identity
                })
            elif isinstance(f, dict):
                normalized.append(f)
        fixes = normalized

        error_context = str(error_context or "")

        try:
            # ---------------- ROOT CAUSE ----------------
            root_cause = {}
            if root_cause_extractor:
                try:
                    root_cause = root_cause_extractor.extract(error_context)
                except Exception:
                    root_cause = {}

            root_type = root_cause.get("type") if isinstance(root_cause, dict) else None

            # ---------------- STRATEGY ----------------
            strategies = ["generic_fix"]

            if strategy_tree:
                try:
                    base = strategy_tree.decide(root_cause)
                    expanded = strategy_tree.expand(base)
                    strategies = expanded if isinstance(expanded, list) else ["generic_fix"]
                except Exception:
                    strategies = ["generic_fix"]

            if self.strategy_learning_engine and isinstance(strategies, list):
                try:
                    strategies = self.strategy_learning_engine.rank(root_type, strategies)
                except Exception:
                    pass

            # ---------------- FAILURE FILTER ----------------
            if failure_memory:
                try:
                    failed = set(failure_memory.get_failed_fixes(error_context))

                    def is_failed(f):
                        raw = f.get("__raw__") if isinstance(f, dict) else None
                        return str(f) in failed or (raw and raw in failed)

                    fixes = [f for f in fixes if not is_failed(f)]

                except Exception:
                    pass

            # ---------------- SCORING ----------------
            engine = confidence_engine or self.confidence_engine

            scored = []
            for f in fixes:
                try:
                    if engine:
                        score = engine.score(
                            f,
                            error_context,
                            memory_adapter=failure_memory,
                            reinforcement_engine=reinforcement_engine  # 🔒 restored
                        )
                    else:
                        score = 0
                except Exception:
                    score = 0

                scored.append((f, score))

            scored.sort(key=lambda x: x[1], reverse=True)
            fixes = [f for f, _ in scored]

            # ---------------- EXPLORE ----------------
            explore = False
            exploit, explore_pool = fixes, []

            if exploration_controller:
                try:
                    explore = exploration_controller.should_explore()

                    try:
                        result = exploration_controller.split(fixes)
                        if isinstance(result, tuple) and len(result) == 2:
                            exploit, explore_pool = result
                    except Exception:
                        pass

                except Exception:
                    pass

            selected_fixes = explore_pool if explore and explore_pool else exploit

            if not selected_fixes:
                selected_fixes = fixes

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
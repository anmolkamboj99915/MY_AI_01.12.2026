from typing import List, Callable, Any


class LoopController:
    """
    SINGLE LOOP CONTROLLER (CRITICAL)

    Guarantees:
    - ONLY one execution loop exists
    - NO nested loops
    - NO fallback loops
    - deterministic execution order

    This becomes the ONLY place where iteration happens.
    """

    def run(
        self,
        goals: List[Any],
        executor_fn: Callable[[Any], Any]
    ) -> List[Any]:
        """
        Parameters:
        - goals: list of goal objects
        - executor_fn: function(goal) → result

        Returns:
        - flat list of results
        """

        # -------------------------
        # INPUT SAFETY
        # -------------------------

        if not isinstance(goals, list) or not goals:
            return []

        if not callable(executor_fn):
            return []

        results = []

        # -------------------------
        # 🔥 SINGLE LOOP (ONLY LOOP IN SYSTEM)
        # -------------------------

        for goal in goals:

            try:
                result = executor_fn(goal)

                # -------------------------
                # NORMALIZE OUTPUT
                # -------------------------

                if isinstance(result, dict):
                    results.append(result)

                elif isinstance(result, list):
                    for item in result:
                        if isinstance(item, dict):
                            results.append(item)

                elif isinstance(result, (tuple, set)):
                    for item in result:
                        if isinstance(item, dict):
                            results.append(item)

                elif result is not None:
                    results.append({
                        "result": result,
                        "goal": goal
                    })

            except Exception as e:
                results.append({
                    "error": str(e),
                    "goal": goal
                })

        return results
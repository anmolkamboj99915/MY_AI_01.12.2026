from typing import Dict, Any, Callable
import copy



class RefinementLoop:
    """
    Single unified refinement loop.

    Replaces:
    - retry loops
    - fixed refinement attempts
    - scattered improvement logic

    Guarantees:
    - single control loop
    - measurable improvement
    - safe termination
    """

    def __init__(self, max_iterations: int = 5, target_score: int = 75):
        self.max_iterations = max_iterations
        self.target_score = target_score

    # -------------------------
    # PUBLIC API
    # -------------------------

    def run(
        self,
        initial_plan: Dict[str, Any],
        evaluate_fn: Callable[[Dict[str, Any]], int],
        improve_fn: Callable[[Dict[str, Any]], Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Parameters:
        - initial_plan: first generated plan
        - evaluate_fn: returns score (0–100)
        - improve_fn: returns improved plan

        Returns:
        - best plan after loop
        """

        if not isinstance(initial_plan, dict):
            return {}

        current_plan = copy.deepcopy(initial_plan)

        try:
            best_score = int(evaluate_fn(current_plan))
            best_plan = copy.deepcopy(current_plan)
        except Exception:
            best_score = 0
            best_plan = copy.deepcopy(current_plan)

        iteration = 0
        max_iter = max(1, int(self.max_iterations))
        stagnation_count = 0
        max_stagnation = 3
        while iteration < max_iter:
            iteration += 1
            # ✅ exit if already good
            if best_score >= self.target_score:
                break

            try:
                improved_plan = improve_fn(current_plan)

                if not isinstance(improved_plan, dict):
                    break

                improved_plan = copy.deepcopy(improved_plan)
            except Exception:
                break

            try:
                new_score = int(evaluate_fn(improved_plan))
            except Exception:
                new_score = best_score
                
            # 🔥 track best improvement globally
            if new_score > best_score:
                best_score = new_score
                best_plan = copy.deepcopy(improved_plan)
                stagnation_count = 0
                current_plan = improved_plan
                continue

            # 🔥 allow few non-improving iterations before stopping
            if new_score <= best_score:
                if improved_plan.get("_refined") or improved_plan.get("_refinement_note"):
                    stagnation_count += 1
                    if stagnation_count > max_stagnation:
                        break
                    current_plan = improved_plan
                    continue
                else:
                    break

        return best_plan
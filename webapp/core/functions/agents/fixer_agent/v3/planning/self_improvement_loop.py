import json


class SelfImprovementLoop:
    """
    Controlled self-improvement mechanism.
    """

    MAX_CYCLES = 2

    def run(
        self,
        project_path,
        file_map,
        goal_generator,
        planner,
        executor_callback,
        learning_callback=None
    ):
        if not isinstance(file_map, dict):
            return []

        results = []

        try:
            cycle = 0

            while cycle < self.MAX_CYCLES:
                cycle += 1
                cycle_changes = False

                for file_path, code in file_map.items():
                    try:
                        goals = goal_generator.generate(
                            file_path,
                            code,
                            error_context=""
                        )

                        if not isinstance(goals, list) or not goals:
                            continue

                        # 🔒 scoped dedup (per file per cycle)
                        seen_goals = set()
                        unique_goals = []

                        for g in goals:
                            try:
                                key = json.dumps(g, sort_keys=True)
                            except Exception:
                                key = str(g)

                            if key not in seen_goals:
                                seen_goals.add(key)
                                unique_goals.append(g)

                        if not unique_goals:
                            continue

                        goals = unique_goals

                        plan = planner.build([], goals)

                        if not isinstance(plan, list) or not plan:
                            continue

                        result = executor_callback(
                            plan,
                            file_path,
                            code
                        )

                        # 🔒 safe update
                        if (
                            isinstance(result, dict)
                            and result.get("changed")
                            and isinstance(result.get("code"), str)
                            and result.get("code").strip()
                        ):
                            file_map[file_path] = result.get("code")
                            cycle_changes = True

                        if learning_callback and isinstance(result, dict):
                            try:
                                learning_callback(file_path, goals, result)
                            except Exception:
                                pass

                        results.append({
                            "file": file_path,
                            "cycle": cycle,
                            "result": result
                        })

                    except Exception:
                        continue

                if not cycle_changes:
                    break

        except Exception:
            return results

        return results
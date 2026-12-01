class SimulationMode:
    """
    Dry-run execution mode.
    """

    def run(
        self,
        file_path,
        original_code,
        decision_payload,
        planner,
        patch_engine,
        safety_guard,
        diff_tracker,
        semantic_scorer
    ):
        if not isinstance(original_code, str):
            return {
                "success": False,
                "reason": "invalid_code"
            }

        # 🔥 FIX 1: safe decision_payload handling
        if not isinstance(decision_payload, dict):
            decision_payload = {}

        try:
            updated_code = original_code
            changes = {
                "changed": False,
                "change_size": 0,
                "added_lines": [],
                "removed_lines": []
            }

            fixes = decision_payload.get("selected_fixes", [])
            if not isinstance(fixes, list):
                fixes = []

            # 🔹 Build plan
            plan = planner.build(fixes) if planner and hasattr(planner, "build") else []
            if not isinstance(plan, list):
                plan = []

            for step in plan:
                if not isinstance(step, dict):
                    continue

                step_fixes = step.get("fixes", [])
                if not isinstance(step_fixes, list):
                    continue

                for fix in step_fixes:

                    # 🔹 Safety check
                    try:
                        if safety_guard and hasattr(safety_guard, "is_safe"):
                            if not safety_guard.is_safe(fix):
                                continue
                    except Exception:
                        continue

                    before = updated_code

                    try:
                        if not patch_engine or not hasattr(patch_engine, "apply"):
                            continue

                        candidate = patch_engine.apply(updated_code, fix)
                    except Exception:
                        continue

                    # 🔥 FIX 2: candidate validation
                    if not isinstance(candidate, str):
                        continue

                    try:
                        diff = diff_tracker.track(before, candidate) if diff_tracker else {}
                    except Exception:
                        diff = {}

                    if not isinstance(diff, dict) or not diff.get("changed"):
                        continue

                    updated_code = candidate
                    changes = {
                        "changed": True,
                        "change_size": changes.get("change_size", 0) + diff.get("change_size", 0),
                        "added_lines": changes.get("added_lines", []) + diff.get("added_lines", []),
                        "removed_lines": changes.get("removed_lines", []) + diff.get("removed_lines", [])
                    }

            # 🔥 FIX 3: safe semantic scoring
            score = 0
            try:
                if semantic_scorer and hasattr(semantic_scorer, "score"):
                    score = semantic_scorer.score(
                        original_code,
                        updated_code,
                        decision_payload.get("root_cause", {})
                    )
            except Exception:
                score = 0

            return {
                "success": updated_code != original_code,
                "preview_code": updated_code,
                "changes": changes,
                "score": score
            }

        except Exception as e:
            return {
                "success": False,
                "reason": str(e)[:200]
            }
class FixFlowController:

    def execute(
        self,
        file_path,
        original_code,
        decision_payload,
        planner,
        patch_engine,
        safety_guard,
        diff_tracker,
        validator,
        sandbox,
        tester,
        semantic,
        adaptive_validator,
        version_manager,
        request_id=None,
        impact_analyzer=None,
        semantic_diff_engine=None,
        regression_detector=None,
        differential_tester=None,
        symbol_table=None,
        consistency_validator=None,
        contract_validator=None,
    ):

        if not isinstance(decision_payload, dict):
            return {"success": False, "reason": "invalid_decision"}

        if not isinstance(original_code, str):
            return {"success": False, "reason": "invalid_code"}

        try:
            fixes = decision_payload.get("selected_fixes", [])
            if not isinstance(fixes, list):
                fixes = []

            # 🔹 snapshot
            if version_manager:
                try:
                    version_manager.save_snapshot(file_path, original_code)
                except Exception:
                    pass

            updated_code = original_code
            sandbox_result = {}

            # 🔹 plan
            if not planner or not hasattr(planner, "build"):
                return {"success": False, "code": original_code, "changed": False, "reason": "invalid_planner"}

            plan = planner.build(fixes)
            if not isinstance(plan, list):
                return {"success": False, "code": original_code, "changed": False, "reason": "invalid_plan"}

            for step in plan:
                if not isinstance(step, dict):
                    continue

                step_fixes = step.get("fixes", [])
                if not isinstance(step_fixes, list):
                    continue

                for fix in step_fixes:

                    # 🔥 FIX 1: safe guard check
                    try:
                        if safety_guard and hasattr(safety_guard, "is_safe"):
                            if not safety_guard.is_safe(fix):
                                continue
                    except Exception:
                        continue

                    before = updated_code

                    prev_sandbox_result = {}
                    if sandbox and hasattr(sandbox, "run_code"):
                        try:
                            prev_sandbox_result = sandbox.run_code(before)
                        except Exception:
                            pass

                    if not patch_engine or not hasattr(patch_engine, "apply"):
                        continue

                    try:
                        candidate = patch_engine.apply(updated_code, fix)
                        if not isinstance(candidate, str):
                            continue

                        if impact_analyzer and hasattr(impact_analyzer, "analyze"):
                            impact = impact_analyzer.analyze(updated_code, candidate)
                            if hasattr(impact_analyzer, "is_safe") and not impact_analyzer.is_safe(impact):
                                continue
                    except Exception:
                        continue

                    try:
                        if diff_tracker and hasattr(diff_tracker, "track"):
                            diff = diff_tracker.track(before, candidate)
                        else:
                            diff = {"changed": before != candidate}
                    except Exception:
                        diff = {"changed": False}

                    # 🔥 FIX 2: safe differential tester
                    if differential_tester and hasattr(differential_tester, "compare") and sandbox:
                        try:
                            check = differential_tester.compare(before, candidate, sandbox)
                            if not isinstance(check, dict) or not check.get("consistent"):
                                continue
                        except Exception:
                            continue

                    if not diff.get("changed"):
                        continue

                    # 🔥 FIX 4: semantic diff integration
                    if semantic_diff_engine and hasattr(semantic_diff_engine, "analyze"):
                        try:
                            sem_diff = semantic_diff_engine.analyze(before, candidate)
                            if isinstance(sem_diff, dict) and sem_diff.get("impact") == "high":
                                # allow but mark as risky (future hook)
                                pass
                        except Exception:
                            pass

                    updated_code = candidate

                    # runtime
                    if sandbox and hasattr(sandbox, "run_code"):
                        try:
                            sandbox_result = sandbox.run_code(updated_code)
                        except Exception:
                            continue

                    test_result = {}
                    if tester and hasattr(tester, "run"):
                        try:
                            test_result = tester.run(file_path)
                        except Exception:
                            pass

                    # regression
                    if regression_detector and hasattr(regression_detector, "detect"):
                        reg = regression_detector.detect(prev_sandbox_result, sandbox_result)
                        if reg.get("regression"):
                            if version_manager:
                                rollback = version_manager.rollback(file_path)
                                if isinstance(rollback, str):
                                    updated_code = rollback
                            continue

                    # 🔥 FIX 3: correct validator usage
                    if consistency_validator and hasattr(consistency_validator, "validate"):
                        result = consistency_validator.validate({file_path: candidate})
                        if not isinstance(result, dict) or not result.get("success"):
                            continue

                    if contract_validator and hasattr(contract_validator, "validate"):
                        result = contract_validator.validate({file_path: candidate})
                        if not isinstance(result, dict) or not result.get("success"):
                            continue

                    semantic_score = 0.5
                    if semantic and hasattr(semantic, "score"):
                        try:
                            semantic_score = semantic.score(
                                before,
                                candidate,
                                decision_payload.get("root_cause", {})
                            )
                        except Exception:
                            pass

                    validation = {"success": True}
                    if validator and hasattr(validator, "validate"):
                        validation = validator.validate(
                            sandbox_result,
                            test_result,
                            semantic_score,
                            semantic_threshold=(
                                adaptive_validator.get_threshold()
                                if adaptive_validator and hasattr(adaptive_validator, "get_threshold")
                                else 0.5
                            )
                        )

                    if not isinstance(validation, dict) or not validation.get("success"):
                        if adaptive_validator and hasattr(adaptive_validator, "record"):
                            adaptive_validator.record(False, semantic_score)

                        if version_manager:
                            rollback = version_manager.rollback(file_path)
                            if isinstance(rollback, str):
                                updated_code = rollback

                        continue

                    if adaptive_validator and hasattr(adaptive_validator, "record"):
                        adaptive_validator.record(True, semantic_score)

                    return {
                        "success": True,
                        "code": updated_code,
                        "changed": True,
                        "sandbox_result": sandbox_result
                    }

            if updated_code != original_code:
                if sandbox and hasattr(sandbox, "run_code"):
                    try:
                        sandbox_result = sandbox.run_code(updated_code)
                    except Exception:
                        pass

                return {
                    "success": False,
                    "code": updated_code,
                    "changed": True,
                    "reason": "partial",
                    "sandbox_result": sandbox_result
                }

            return {
                "success": False,
                "code": original_code,
                "changed": False,
                "reason": "no_effect"
            }

        except Exception as e:
            return {
                "success": False,
                "code": original_code,
                "changed": False,
                "reason": str(e)[:200]
            }
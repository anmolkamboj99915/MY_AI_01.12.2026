class BatchExecutor:
    """
    Executes multiple fixes in sequence (batch mode).

    Purpose:
    - allow grouped fix application
    - enable future multi-fix optimization
    - keep execution isolated and reversible
    """

    MAX_BATCH = 50  # safety cap

    def apply_batch(self, base_code, fixes, patch_engine, safety_guard):
        if not isinstance(base_code, str):
            base_code = str(base_code or "")

        if not fixes:
            return base_code

        # 🔒 normalize only valid types
        fixes = [f for f in fixes if isinstance(f, (dict, str))]

        # 🔒 soft cap (only if excessive)
        if len(fixes) > self.MAX_BATCH:
            fixes = fixes[:self.MAX_BATCH]

        updated_code = base_code

        try:
            for fix in fixes:

                original_fix = fix  # 🔒 preserve for safety

                # 🔹 Safety check (use original input)
                if safety_guard and hasattr(safety_guard, "is_safe"):
                    try:
                        if not safety_guard.is_safe(original_fix):
                            continue
                    except Exception:
                        continue

                # 🔒 normalize AFTER safety
                if isinstance(fix, str):
                    fix = {"type": "replace_code", "content": fix}

                if not isinstance(fix, dict):
                    continue

                try:
                    if not patch_engine or not hasattr(patch_engine, "apply") or not callable(getattr(patch_engine, "apply", None)):
                        continue

                    candidate = patch_engine.apply(updated_code, fix)

                    # 🔒 strict validation
                    if not isinstance(candidate, str):
                        continue

                    if candidate != updated_code and candidate.strip():
                        updated_code = candidate

                except Exception:
                    continue

        except Exception:
            return updated_code

        return updated_code

    def simulate_batch(self, base_code, fixes, patch_engine, safety_guard, diff_tracker):
        try:
            new_code = self.apply_batch(
                base_code,
                fixes,
                patch_engine,
                safety_guard
            )

            if diff_tracker and hasattr(diff_tracker, "track"):
                try:
                    diff = diff_tracker.track(base_code, new_code)
                    if isinstance(diff, dict):
                        return {
                            "changed": diff.get("changed", base_code != new_code),
                            "change_size": diff.get("change_size", abs(len(new_code) - len(base_code)))
                        }
                except Exception:
                    pass

            return {
                "changed": base_code != new_code,
                "change_size": min(1000000, abs(len(new_code) - len(base_code)))
            }

        except Exception:
            return {
                "changed": False,
                "change_size": 0
            }
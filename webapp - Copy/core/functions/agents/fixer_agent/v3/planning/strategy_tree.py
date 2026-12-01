class StrategyTree:
    """
    Hierarchical strategy decision system.
    """

    def decide(self, root_cause):
        if not isinstance(root_cause, dict):
            return ["generic_fix"]

        error_type = str(root_cause.get("type") or "").lower().strip()

        try:
            if error_type == "syntax_error":
                return [
                    "syntax_fix",
                    "minimal_change",
                    "generic_fix"
                ]

            if error_type == "missing_dependency":
                return [
                    "import_fix",
                    "minimal_change",
                    "generic_fix"
                ]

            if error_type == "undefined_symbol":
                return [
                    "replace_code",
                    "import_fix",
                    "minimal_change",
                    "generic_fix"
                ]

            if error_type == "type_mismatch":
                return [
                    "replace_code",
                    "minimal_change",
                    "generic_fix"
                ]

            if error_type == "attribute_error":
                return [
                    "replace_code",
                    "minimal_change",
                    "generic_fix"
                ]

            if error_type == "runtime_failure":
                return [
                    "replace_code",
                    "add_code",
                    "minimal_change",
                    "generic_fix"
                ]

            if error_type == "test_failure":
                return [
                    "replace_code",
                    "refactor",
                    "minimal_change",
                    "generic_fix"
                ]

            return ["generic_fix"]

        except Exception:
            return ["generic_fix"]

    def expand(self, strategies):
        if not isinstance(strategies, list):
            return ["generic_fix"]

        try:
            expanded = []

            for s in strategies:
                s = str(s).lower().strip()
                expanded.append(s)

                # 🔒 controlled fallback (NOT aggressive)

                if s == "syntax_fix":
                    expanded.append("replace_code")

                elif s == "import_fix":
                    expanded.append("replace_code")

                elif s == "replace_code":
                    # ⚠️ DO NOT always escalate to add_code
                    expanded.append("minimal_change")

                elif s == "refactor":
                    expanded.append("replace_code")

                elif s == "minimal_change":
                    expanded.append("generic_fix")

            # 🔒 deduplicate (stable)
            seen = set()
            result = []

            for s in expanded:
                if s not in seen:
                    seen.add(s)
                    result.append(s)

            return result

        except Exception:
            return strategies
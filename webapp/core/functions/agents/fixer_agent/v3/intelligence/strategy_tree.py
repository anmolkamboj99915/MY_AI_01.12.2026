class StrategyTree:
    """
    Selects and expands strategies based on root cause.
    """

    def decide(self, root_cause):
        if not isinstance(root_cause, dict):
            return ["generic_fix"]

        error_type = str(root_cause.get("type") or "").lower()

        if error_type == "missing_dependency":
            return ["install_dependency", "import_fix"]

        if error_type == "import_error":
            return ["import_fix", "path_fix"]

        if error_type == "undefined_symbol":
            return ["define_symbol", "import_fix"]

        if error_type == "syntax_error":
            return ["syntax_fix"]

        if error_type == "type_mismatch":
            return ["type_fix", "conversion_fix"]

        if error_type == "attribute_error":
            return ["attribute_fix", "object_fix"]

        if error_type == "runtime_failure":
            return ["runtime_fix", "guard_fix"]

        if error_type == "test_failure":
            return ["logic_fix", "edge_case_fix"]

        return ["generic_fix"]

    def expand(self, strategies):
        if not isinstance(strategies, list):
            return ["generic_fix"]

        expanded = []

        for s in strategies:
            raw = str(s).strip()
            key = raw.lower()

            if key == "import_fix":
                expanded.extend(["add_import", "fix_import_path"])

            elif key == "define_symbol":
                expanded.extend(["create_variable", "create_function"])

            elif key == "syntax_fix":
                expanded.extend(["fix_indentation", "fix_syntax"])

            elif key == "type_fix":
                expanded.extend(["cast_type", "fix_type_usage"])

            elif key == "logic_fix":
                expanded.extend(["adjust_logic", "fix_condition"])

            elif key == "runtime_fix":
                expanded.extend(["add_guard", "handle_exception"])

            # 🔒 cover missing mappings
            elif key == "conversion_fix":
                expanded.append("cast_type")

            elif key == "path_fix":
                expanded.append("fix_import_path")

            elif key == "object_fix":
                expanded.append("attribute_fix")

            elif key == "guard_fix":
                expanded.append("add_guard")

            elif key == "edge_case_fix":
                expanded.append("adjust_logic")

            # 🔒 direct patch ops (pass-through)
            elif key in ("replace_code", "add_code", "delete_code", "refactor"):
                expanded.append(key)

            else:
                expanded.append(raw)

        # 🔒 deduplicate (stable)
        seen = set()
        result = []
        for x in expanded:
            if x not in seen:
                seen.add(x)
                result.append(x)

        return result
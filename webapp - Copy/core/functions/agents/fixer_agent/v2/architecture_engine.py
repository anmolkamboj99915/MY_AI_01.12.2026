class ArchitectureEngine:
    """
    Decides if refactor should be escalated to system level.
    """

    def should_refactor(self, diff_result, related_files):
        if not isinstance(diff_result, dict):
            return False

        change_size = diff_result.get("change_size", 0)

        # large change OR multi-file impact
        if change_size > 50:
            return True

        if isinstance(related_files, list) and len(related_files) > 5:
            return True

        return False

    def generate_strategy(self, error_context):
        """
        High-level strategy suggestion
        """
        if not isinstance(error_context, str):
            return "generic_fix"

        error = error_context.lower()

        if "import" in error:
            return "dependency_cleanup"

        if "undefined" in error or "not defined" in error:
            return "symbol_resolution"

        if "type" in error:
            return "type_alignment"

        return "generic_fix"
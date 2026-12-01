class FixClassifier:
    """
    Converts raw fixes into structured fix objects.
    Ensures every fix has:
    - type
    - action metadata
    """

    FIX_TYPES = [
        "import_fix",
        "syntax_fix",
        "replace_code",
        "add_code",
        "delete_code",
        "refactor"
    ]

    def classify(self, fix):
        """
        :param fix: raw fix (str or dict)
        :return: structured fix dict or None
        """

        if not fix:
            return None

        # ---------------- CASE 1: Already structured ----------------
        if isinstance(fix, dict):
            fix_type = fix.get("type")

            if fix_type in self.FIX_TYPES:
                return fix

            # try to infer type if missing
            content = str(fix.get("fix") or fix.get("code") or "")
        else:
            content = str(fix)

        content_lower = content.lower()

        # ---------------- TYPE DETECTION ----------------
        fix_type = None

        # import fix
        if "import " in content_lower or "from " in content_lower:
            fix_type = "import_fix"

        # syntax fix (very basic heuristics)
        elif any(x in content_lower for x in ["indentation", "syntaxerror", "unexpected token"]):
            fix_type = "syntax_fix"

        # delete
        elif "remove" in content_lower or "delete" in content_lower:
            fix_type = "delete_code"

        # add
        elif "add " in content_lower or "insert" in content_lower:
            fix_type = "add_code"

        # replace
        elif "replace" in content_lower or "change" in content_lower:
            fix_type = "replace_code"

        # fallback
        else:
            fix_type = "refactor"

        # ---------------- STRUCTURE OUTPUT ----------------
        structured = {
            "type": fix_type,
            "content": content
        }

        return structured

    def classify_batch(self, fixes):
        """
        :param fixes: list of raw fixes
        :return: list of structured fixes
        """
        if not isinstance(fixes, list):
            return []

        structured = []

        for fix in fixes:
            classified = self.classify(fix)
            if classified:
                structured.append(classified)

        return structured
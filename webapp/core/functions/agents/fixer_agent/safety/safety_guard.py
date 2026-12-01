class SafetyGuard:
    """
    Ensures fixes are safe before applying.
    Prevents:
    - low-quality fixes
    - destructive changes
    - invalid structures
    """

    MIN_CONTENT_LENGTH = 1   # 🔧 relaxed for structured fixes
    MAX_CONTENT_LENGTH = 10000

    def is_safe(self, fix):
        """
        :param fix: structured fix dict
        :return: bool
        """

        if not isinstance(fix, dict):
            return False

        fix_type = fix.get("type")

        # 🔧 normalize type (pipeline consistency)
        if isinstance(fix_type, str):
            fix_type = fix_type.strip().lower()
        else:
            return False

        content = fix.get("content")

        # ---------------- BASIC VALIDATION ----------------

        # 🔧 allow None for certain fix types
        if content is None and fix_type not in ("delete_code",):
            return False

        if content is not None and not isinstance(content, str):
            content = str(content)

        content = (content or "").strip()

        # 🔧 allow empty content for delete_code
        if not content and fix_type != "delete_code":
            return False

        if content:
            if len(content) < self.MIN_CONTENT_LENGTH:
                return False

            if len(content) > self.MAX_CONTENT_LENGTH:
                return False

        # ---------------- DANGEROUS PATTERNS ----------------

        lowered = content.lower()

        dangerous_patterns = [
            "rm -rf",
            "os.remove",
            "shutil.rmtree",
            "subprocess",
            "eval(",
            "exec(",
        ]

        for pattern in dangerous_patterns:
            if pattern in lowered:
                return False

        # ---------------- TYPE-SPECIFIC RULES ----------------

        if fix_type == "replace_code":
            # 🔧 allow both structured and raw replacements
            if "=>" not in content and not content:
                return False

        elif fix_type == "import_fix":
            if not (
                content.startswith("import ")
                or content.startswith("from ")
            ):
                return False

        elif fix_type == "delete_code":
            # 🔧 allow structured delete (line-based etc.)
            if content and len(content) > 200:
                return False

        elif fix_type == "add_code":
            # 🔧 basic sanity for additions
            if not content:
                return False

        elif fix_type == "refactor":
            # 🔧 refactor must not be empty
            if not content:
                return False

        # ---------------- STRUCTURE VALIDATION ----------------

        # 🔧 optional fields sanity (used by PatchEngine / pipeline)
        line = fix.get("line")
        if line is not None and not isinstance(line, int):
            return False

        position = fix.get("position")
        if position is not None and position not in ("before", "after", "replace"):
            return False

        # ---------------- PASSED ----------------
        return True
class PatchEngine:
    """
    Applies structured fixes to code safely.
    Supports:
    - import addition
    - replace
    - add block
    - delete line
    """

    def apply(self, code, fix):
        if not isinstance(code, str):
            code = str(code or "")

        if isinstance(fix, str):
            fix = {"type": "replace_code", "content": fix}

        if not isinstance(fix, dict):
            return code

        fix_type = fix.get("type")
        content = fix.get("content")

        if not isinstance(content, str) or not content.strip():
            return code

        try:
            if fix_type == "import_fix":
                result = self._add_import(code, content)

            elif fix_type == "replace_code":
                result = self._replace(code, content)

            elif fix_type == "add_code":
                result = self._add_block(code, content)

            elif fix_type == "delete_code":
                result = self._delete(code, content)

            elif fix_type == "syntax_fix":
                result = self._syntax_fix(code, content)

            elif fix_type == "refactor":
                result = self._refactor(code, content)

            else:
                result = code

        except Exception:
            return code

        # 🔒 fallback replace
        if result == code and "=>" in content:
            fallback = self._replace(code, content)
            if fallback != code:
                result = fallback

        # 🔒 CRITICAL: prevent accidental wipe
        if isinstance(result, str) and result.strip():
            return result

        return code

    # ---------------- OPERATIONS ----------------

    def _add_import(self, code, line):
        lines = code.splitlines()

        if any(l.strip() == line.strip() for l in lines):
            return code

        insert_index = 0

        for i, l in enumerate(lines):
            stripped = l.strip()

            # preserve header
            if stripped.startswith("#!") or "coding" in stripped:
                insert_index = i + 1
                continue

            # only top-level imports (no indentation)
            if (l == l.lstrip()) and (
                stripped.startswith("import ") or stripped.startswith("from ")
            ):
                insert_index = i + 1

        lines.insert(insert_index, line)
        return "\n".join(lines)

    def _replace(self, code, content):
        if "=>" not in content:
            return code

        try:
            old, new = content.split("=>", 1)
            old = old.strip()
            new = new.strip()

            if not old or old not in code:
                return code

            lines = code.splitlines()
            new_lines = []

            for l in lines:
                stripped = l.strip()

                if stripped == old:
                    # preserve indentation
                    indent = l[:len(l) - len(l.lstrip())]
                    new_lines.append(indent + new)

                elif old in l and len(old) < len(l) * 0.8:
                    # controlled partial replace
                    new_lines.append(l.replace(old, new, 1))
                else:
                    new_lines.append(l)

            return "\n".join(new_lines)

        except Exception:
            return code

    def _add_block(self, code, content):
        normalized = content.strip()
        if normalized in code:
            return code

        if not code.endswith("\n"):
            code += "\n"

        return code + content + "\n"

    def _delete(self, code, content):
        lines = code.splitlines()
        target = content.strip()

        new_lines = []

        for l in lines:
            stripped = l.strip()

            # exact match
            if stripped == target:
                continue

            # controlled partial match (restored safety)
            elif target in stripped and len(stripped) < len(target) * 2:
                continue

            new_lines.append(l)

        return "\n".join(new_lines)

    def _syntax_fix(self, code, content):
        result = self._replace(code, content)
        return result if result != code else code

    def _refactor(self, code, content):
        return code
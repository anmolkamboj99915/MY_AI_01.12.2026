from core.functions.logging.logger import log_error


class ASTPatcher:
    """
    Stage-7: AST-based Patch Engine (Controlled)

    Supports:
    - line replacement
    - variable fix (None → [])
    - safe import insertion
    """

    def apply(self, code, fixes):
        try:
            if not isinstance(code, str):
                return code

            if not isinstance(fixes, list):
                return code

            lines = code.splitlines()

            for fix in fixes:
                try:
                    if not isinstance(fix, dict):
                        continue

                    confidence = fix.get("confidence", 0)
                    if confidence < 60:
                        continue

                    action = fix.get("action")
                    fix_code = fix.get("fix")
                    line_no = fix.get("line")

                    # ---- LINE REPLACEMENT ----
                    if action == "modify" and isinstance(line_no, int):
                        index = line_no - 1
                        if 0 <= index < len(lines):
                            new_line = self._extract_replacement(fix_code)
                            if new_line:
                                lines[index] = new_line

                    # ---- IMPORT INSERT ----
                    elif action == "add_import":
                        import_line = self._clean_import(fix_code)
                        if import_line:
                            if import_line not in lines:
                                insert_index = self._find_import_insertion_index(lines)
                                lines.insert(insert_index, import_line)

                    # ---- SIMPLE NONE FIX ----
                    elif isinstance(fix_code, str) and "none" in fix_code.lower():
                        lines = self._replace_none_assignments(lines)

                except Exception as e:
                    log_error(f"[AST_PATCHER] Fix failed → {e}")

            return "\n".join(lines)

        except Exception as e:
            log_error(f"[AST_PATCHER] Apply failed → {e}")
            return code

    def _extract_replacement(self, fix_code):
        try:
            if not isinstance(fix_code, str):
                return None

            fix_code = fix_code.strip()

            if "=" in fix_code:
                return fix_code

            return None
        except Exception:
            return None

    def _clean_import(self, fix_code):
        try:
            if not isinstance(fix_code, str):
                return None

            fix_code = fix_code.replace("Add import statement:", "").strip()

            if fix_code.startswith("import") or fix_code.startswith("from"):
                return fix_code

            return None
        except Exception:
            return None

    def _replace_none_assignments(self, lines):
        try:
            new_lines = []

            for line in lines:
                if "= None" in line:
                    new_lines.append(line.replace("= None", "= []"))
                else:
                    new_lines.append(line)

            return new_lines

        except Exception:
            return lines

    def _find_import_insertion_index(self, lines):
        """
        ✅ FIX: avoid breaking shebang / encoding / docstring / existing imports
        """
        try:
            insert_index = 0
            in_docstring = False

            for i, line in enumerate(lines):
                stripped = line.strip()

                # Skip shebang
                if i == 0 and stripped.startswith("#!"):
                    insert_index = i + 1
                    continue

                # Skip encoding
                if "coding" in stripped and stripped.startswith("#"):
                    insert_index = i + 1
                    continue

                # Handle docstring block
                if stripped.startswith(("'''", '"""')):
                    if not in_docstring:
                        in_docstring = True
                        insert_index = i + 1
                        continue
                    else:
                        in_docstring = False
                        insert_index = i + 1
                        continue

                if in_docstring:
                    insert_index = i + 1
                    continue

                # Existing imports → insert after last import
                if stripped.startswith("import") or stripped.startswith("from"):
                    insert_index = i + 1
                    continue

                break

            return insert_index

        except Exception:
            return 0
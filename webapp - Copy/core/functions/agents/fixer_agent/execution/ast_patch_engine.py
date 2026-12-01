import ast


class ASTPatchEngine:
    """
    Performs safe AST-based modifications.
    Used for:
    - adding imports
    - simple replacements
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
            tree = ast.parse(code)
        except Exception:
            return code

        try:
            if fix_type == "import_fix":
                return self._add_import(tree, code, content)

            elif fix_type == "replace_code":
                return self._replace_literal(tree, code, content)

        except Exception:
            return code

        return code

    # ---------------- OPERATIONS ----------------

    def _add_import(self, tree, original_code, import_line):
        if import_line in original_code:
            return original_code

        try:
            import_node = ast.parse(import_line).body[0]
        except Exception:
            return original_code

        if not isinstance(import_node, (ast.Import, ast.ImportFrom)):
            return original_code

        insert_index = 0

        for i, node in enumerate(tree.body):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                insert_index = i + 1

            # allow docstring(s) at top (not just index 0)
            elif isinstance(node, ast.Expr) and isinstance(
                getattr(node, "value", None), ast.Constant
            ) and isinstance(node.value.value, str):
                insert_index = i + 1

            else:
                break  # stop at first real code

        tree.body.insert(insert_index, import_node)

        return self._to_code(tree, original_code)

    def _replace_literal(self, tree, original_code, content):
        if "=>" not in content:
            return original_code

        old, new = content.split("=>", 1)
        old = old.strip().strip('"').strip("'")
        new = new.strip()

        # try literal eval
        try:
            new_value = ast.literal_eval(new)
            use_literal = True
        except Exception:
            use_literal = False
            new_value = new  # 🔒 restore fallback

        class ReplaceTransformer(ast.NodeTransformer):
            def visit_Constant(self, node):
                if isinstance(node.value, str) and node.value == old:
                    if use_literal:
                        return ast.copy_location(ast.Constant(value=new_value), node)
                    else:
                        return ast.copy_location(ast.Constant(value=new_value), node)
                return node

        try:
            transformer = ReplaceTransformer()
            new_tree = transformer.visit(tree)
            ast.fix_missing_locations(new_tree)

            result = self._to_code(new_tree, original_code)
            return result if result != original_code else original_code

        except Exception:
            return original_code

    # ---------------- UTILS ----------------

    def _to_code(self, tree, fallback):
        if not hasattr(ast, "unparse"):
            return fallback

        try:
            result = ast.unparse(tree)

            if not isinstance(result, str) or not result.strip():
                return fallback

            # relaxed safety (prevent catastrophic shrink only)
            if len(result) < len(fallback) * 0.3:
                return fallback

            return result

        except Exception:
            return fallback
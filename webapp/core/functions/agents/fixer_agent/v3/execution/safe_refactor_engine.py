import ast


class SafeRefactorEngine:
    """
    Performs SAFE, minimal refactors.
    """

    MAX_CODE_SIZE = 1_000_000

    def refactor(self, code):
        if not isinstance(code, str):
            code = str(code or "")

        code = code[:self.MAX_CODE_SIZE]

        try:
            tree = ast.parse(code)
        except Exception:
            return code

        try:
            tree = self._remove_duplicate_imports(tree)
            tree = self._remove_pass_duplicates(tree)

            result = self._to_code(tree, code)

            # 🔒 strict safety check
            if not isinstance(result, str) or not result.strip():
                return code

            # 🔒 prevent aggressive structural change
            if abs(len(result) - len(code)) > len(code) * 0.4:
                return code

            return result

        except Exception:
            return code

    def _remove_duplicate_imports(self, tree):
        seen = set()
        new_body = []

        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):

                if isinstance(node, ast.Import):
                    key = tuple(
                        (alias.name, alias.asname or "")
                        for alias in node.names
                    )

                elif isinstance(node, ast.ImportFrom):
                    key = (
                        node.module,
                        node.level,
                        tuple(
                            (alias.name, alias.asname or "")
                            for alias in node.names
                        )
                    )
                else:
                    key = None

                if key in seen:
                    continue
                seen.add(key)

            new_body.append(node)

        tree.body = new_body
        return tree

    def _remove_pass_duplicates(self, tree):
        class Transformer(ast.NodeTransformer):

            def visit_FunctionDef(self, node):
                node.body = self._clean_pass(node.body)
                return self.generic_visit(node)

            def visit_ClassDef(self, node):
                node.body = self._clean_pass(node.body)
                return self.generic_visit(node)

            def visit_If(self, node):
                node.body = self._clean_pass(node.body)
                node.orelse = self._clean_pass(node.orelse)
                return self.generic_visit(node)

            def visit_Try(self, node):
                node.body = self._clean_pass(node.body)
                node.finalbody = self._clean_pass(node.finalbody)
                node.orelse = self._clean_pass(node.orelse)
                for handler in node.handlers:
                    handler.body = self._clean_pass(handler.body)
                return self.generic_visit(node)

            def _clean_pass(self, body):
                new_body = []
                prev_pass = False

                for stmt in body:
                    if isinstance(stmt, ast.Pass):
                        if prev_pass:
                            continue
                        prev_pass = True
                    else:
                        prev_pass = False

                    new_body.append(stmt)

                if not new_body:
                    return [ast.Pass()]

                return new_body

        try:
            transformer = Transformer()
            tree = transformer.visit(tree)
            ast.fix_missing_locations(tree)
            return tree
        except Exception:
            return tree

    def _to_code(self, tree, fallback):
        try:
            if not hasattr(ast, "unparse"):
                return fallback

            result = ast.unparse(tree)

            if isinstance(result, str) and result.strip():
                return result

            return fallback

        except Exception:
            return fallback
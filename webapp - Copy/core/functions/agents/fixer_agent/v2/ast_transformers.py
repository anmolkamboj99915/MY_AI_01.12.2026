import ast


class ASTTransformers:
    """
    Advanced AST transformations:
    - function rename
    - variable rename
    - safe refactor operations
    """

    def rename_function(self, tree, old_name, new_name):
        class Transformer(ast.NodeTransformer):
            def visit_FunctionDef(self, node):
                if node.name == old_name:
                    node.name = new_name
                return self.generic_visit(node)

            def visit_Call(self, node):
                if isinstance(node.func, ast.Name) and node.func.id == old_name:
                    node.func.id = new_name
                return self.generic_visit(node)

        return Transformer().visit(tree)

    def rename_variable(self, tree, old_name, new_name):
        class Transformer(ast.NodeTransformer):
            def visit_Name(self, node):
                if node.id == old_name:
                    node.id = new_name
                return node

        return Transformer().visit(tree)

    def apply(self, tree, content):
        """
        Supported formats:
        - FUNC_RENAME:old:new
        - VAR_RENAME:old:new
        """

        if not isinstance(content, str):
            return tree

        try:
            parts = content.split(":")

            if len(parts) < 3:
                return tree

            op = parts[0].strip()
            old = parts[1].strip()
            new = parts[2].strip()

            if not old or not new:
                return tree

            if op == "FUNC_RENAME":
                return self.rename_function(tree, old, new)

            if op == "VAR_RENAME":
                return self.rename_variable(tree, old, new)

        except Exception:
            return tree

        return tree
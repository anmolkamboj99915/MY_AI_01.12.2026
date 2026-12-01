import ast


def extract_definitions(tree, module):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(tree, ast.AST):
        raise TypeError("tree must be an AST")

    if not isinstance(module, str):
        raise TypeError("module must be a string")

    module = module.strip()
    if not module:
        raise ValueError("module cannot be empty")

    functions = {}
    classes = {}

    # =========================
    # VISITOR
    # =========================
    class DefinitionVisitor(ast.NodeVisitor):
        def __init__(self):
            self.scope = []

        def visit_FunctionDef(self, node):
            self._handle_function(node)
            self.generic_visit(node)

        def visit_AsyncFunctionDef(self, node):
            self._handle_function(node)
            self.generic_visit(node)

        def visit_ClassDef(self, node):
            name = getattr(node, "name", None)

            if isinstance(name, str) and name:
                self.scope.append(name)

                key = f"{module}." + ".".join(self.scope)

                lineno = getattr(node, "lineno", 0)
                if not isinstance(lineno, int):
                    lineno = 0

                classes[key] = {
                    "name": name,
                    "module": module,
                    "lineno": lineno
                }

                self.generic_visit(node)
                self.scope.pop()
            else:
                self.generic_visit(node)

        def _handle_function(self, node):
            name = getattr(node, "name", None)

            if isinstance(name, str) and name:
                self.scope.append(name)

                key = f"{module}." + ".".join(self.scope)

                lineno = getattr(node, "lineno", 0)
                if not isinstance(lineno, int):
                    lineno = 0

                functions[key] = {
                    "name": name,
                    "module": module,
                    "lineno": lineno
                }

                self.scope.pop()

    # =========================
    # EXECUTION
    # =========================
    DefinitionVisitor().visit(tree)

    return {
        "functions": functions,
        "classes": classes
    }
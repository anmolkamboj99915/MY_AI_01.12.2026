import ast
from core.logger import log_error


class ASTApplier:
    """
    LEVEL 3:
    - Advanced structural transformations
    - Logic safety + runtime protection
    """

    def apply(self, code: str, patches: list) -> str:
        if not code or not patches:
            return None

        try:
            try:
                tree = ast.parse(code)
            except SyntaxError:
                return None  # fallback to PatchApplier

            transformer = _PatchTransformer(patches)
            new_tree = transformer.visit(tree)

            ast.fix_missing_locations(new_tree)

            return ast.unparse(new_tree)

        except Exception as e:
            log_error(f"[AST_APPLIER] Failed: {e}")
            return None


class _PatchTransformer(ast.NodeTransformer):
    def __init__(self, patches):
        self.patches = patches

    # ------------------ FUNCTION LEVEL ------------------ #

    def visit_FunctionDef(self, node):
        node = self.generic_visit(node)

        for patch in self.patches:

            # 🔁 rename function
            if patch.get("type") == "rename_function":
                if node.name == patch.get("target"):
                    node.name = patch.get("replacement")

            # ➕ insert at top
            if patch.get("type") == "insert_at_top":
                if node.name == patch.get("target"):
                    stmt = self._stmt(patch.get("code"))
                    if stmt:
                        node.body.insert(0, stmt)

            # 🧠 ensure return
            if patch.get("type") == "ensure_return":
                if node.name == patch.get("target"):
                    if not any(isinstance(n, ast.Return) for n in node.body):
                        node.body.append(ast.Return(value=ast.Constant(value=None)))

            # 🛡 wrap function in try/except
            if patch.get("type") == "wrap_try_except":
                if node.name == patch.get("target"):
                    node.body = [
                        ast.Try(
                            body=node.body,
                            handlers=[
                                ast.ExceptHandler(
                                    type=ast.Name(id="Exception", ctx=ast.Load()),
                                    name="e",
                                    body=[
                                        ast.Expr(
                                            value=ast.Call(
                                                func=ast.Name(id="print", ctx=ast.Load()),
                                                args=[ast.Name(id="e", ctx=ast.Load())],
                                                keywords=[]
                                            )
                                        ),
                                        ast.Return(value=ast.Constant(value=None))
                                    ]
                                )
                            ],
                            orelse=[],
                            finalbody=[]
                        )
                    ]

        return node

    # ------------------ LOOP LEVEL ------------------ #

    def visit_For(self, node):
        node = self.generic_visit(node)

        for patch in self.patches:
            if patch.get("type") == "wrap_loop_safe":
                target = patch.get("target")

                # ✅ only apply if target matches (optional safety)
                if target and target not in ast.unparse(node):
                    continue

                return ast.Try(
                    body=[node],
                    handlers=[
                        ast.ExceptHandler(
                            type=ast.Name(id="Exception", ctx=ast.Load()),
                            name="e",
                            body=[ast.Pass()]
                        )
                    ],
                    orelse=[],
                    finalbody=[]
                )

        return node

    # ------------------ BINOP FIX ------------------ #

    def visit_BinOp(self, node):
        node = self.generic_visit(node)

        for patch in self.patches:
            if patch.get("type") == "safe_division":
                if isinstance(node.op, ast.Div):

                    return ast.IfExp(
                        test=ast.Compare(
                            left=node.right,
                            ops=[ast.NotEq()],
                            comparators=[ast.Constant(value=0)]
                        ),
                        body=node,
                        orelse=ast.Constant(value=0)
                    )

        return node

    # ------------------ VARIABLE LEVEL ------------------ #

    def visit_Name(self, node):
        for patch in self.patches:
            if patch.get("type") == "rename_variable":
                if node.id == patch.get("target"):
                    node.id = patch.get("replacement")
        return node

    # ------------------ MODULE LEVEL ------------------ #

    def visit_Module(self, node):
        node = self.generic_visit(node)

        for patch in self.patches:

            if patch.get("type") == "insert_global":
                stmt = self._stmt(patch.get("code"))
                if stmt:
                    node.body.insert(0, stmt)

        return node

    # ------------------ HELPERS ------------------ #

    def _stmt(self, code: str):
        try:
            parsed = ast.parse(code)

            # ✅ enforce exactly one statement
            if len(parsed.body) != 1:
                return None

            return parsed.body[0]

        except Exception:
            return None
        
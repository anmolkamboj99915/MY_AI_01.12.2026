import ast
from core.logger import log_error


class ASTPatchEngine:
    """
    PURPOSE:
    - Safe AST-based modifications (next-gen patching)
    - Works alongside ASTApplier (not replacing it)
    - Handles simple semantic fixes deterministically

    DESIGN:
    - Accept structured fix instructions (dict)
    - Apply minimal AST transformations
    - NEVER break code structure

    GUARANTEE:
    - Never raises exception outward
    - Always returns valid code OR original code
    """

    def apply(self, code: str, fix_instructions: dict) -> str:
        if not code or not fix_instructions:
            return code

        # normalize input
        if isinstance(fix_instructions, list):
            if not fix_instructions:
                return code
            fix_instructions = fix_instructions[0]  # minimal safe support

        if not isinstance(fix_instructions, dict):
            return code

        try:
            tree = ast.parse(code)
        except Exception:
            return code

        try:
            transformer = _SafeTransformer(fix_instructions)
            new_tree = transformer.visit(tree)
            ast.fix_missing_locations(new_tree)

            try:
                new_code = ast.unparse(new_tree)
            except Exception:
                return code

            # safety check
            if not new_code or not new_code.strip():
                return code

            return new_code

        except Exception as e:
            log_error(f"[AST_PATCH_ENGINE] Failed: {e}")
            return code


class _SafeTransformer(ast.NodeTransformer):
    """
    INTERNAL:
    - Controlled AST modifications
    - Only supports safe transformations
    """

    def __init__(self, instructions: dict):
        self.instructions = instructions

    # ---------------------------
    # VARIABLE RENAME
    # ---------------------------
    def visit_Name(self, node):
        try:
            rename_from = self.instructions.get("rename_from")
            rename_to = self.instructions.get("rename_to")

            if rename_from and rename_to:
                if node.id == rename_from:
                    node.id = rename_to

        except Exception:
            pass

        return node

    # ---------------------------
    # FUNCTION RENAME
    # ---------------------------
    def visit_FunctionDef(self, node):
        node = self.generic_visit(node)

        try:
            # ---------------------------
            # FUNCTION RENAME
            # ---------------------------
            rename_from = self.instructions.get("rename_function_from")
            rename_to = self.instructions.get("rename_function_to")

            if rename_from and rename_to:
                if node.name == rename_from:
                    node.name = rename_to

            # ---------------------------
            # ENSURE FUNCTION RETURN
            # ---------------------------
            target = self.instructions.get("ensure_return")

            if target and node.name == target:
                has_return = any(isinstance(n, ast.Return) for n in node.body)
                if not has_return:
                    node.body.append(ast.Return(value=ast.Constant(value=None)))

        except Exception:
            pass

        return node

    # ---------------------------
    # SAFE DIVISION (x / y → x / y if y != 0 else 0)
    # ---------------------------
    def visit_BinOp(self, node):
        node = self.generic_visit(node)

        try:
            if self.instructions.get("safe_division"):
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
        except Exception:
            pass

        return node
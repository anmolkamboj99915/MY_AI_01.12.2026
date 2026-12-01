import ast
from core.logger import log_error


class DependencyGraph:
    """
    PURPOSE:
    - Extract dependencies from Python code
    - Enable multi-file intelligence
    - Help cross-file fix propagation

    OUTPUT:
    {
        "imports": [...],
        "from_imports": [...],
        "functions": [...],
        "classes": [...]
    }

    GUARANTEE:
    - Never raises exception
    - Always returns structured dict
    """
    def __init__(self):
        self.graph = {}


    def update(self, path: str, data: dict):
        try:
            if not path:
                return

            self.graph[path] = data

        except Exception as e:
            log_error(f"[DEPENDENCY_GRAPH] Update failed: {e}")


    def get(self, path: str) -> dict:
        return self.graph.get(path, self._empty(path))


    def all(self) -> dict:
        return self.graph

    def build(self, path: str, code: str) -> dict:
        if not code or not isinstance(code, str):
            return self._empty(path)

        try:
            tree = ast.parse(code)
        except Exception:
            return self._empty(path)

        try:
            imports = []
            from_imports = []
            functions = []
            classes = []

            for node in ast.walk(tree):

                # ---------------------------
                # import x
                # ---------------------------
                if isinstance(node, ast.Import):
                    for n in node.names:
                        if n.name:
                            imports.append(n.name)

                # ---------------------------
                # from x import y
                # ---------------------------
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    for n in node.names:
                        name = n.name
                        if name:
                            from_imports.append({
                                "module": module,
                                "name": name
                            })

                # ---------------------------
                # function definitions
                # ---------------------------
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    functions.append(node.name)

                # ---------------------------
                # class definitions
                # ---------------------------
                elif isinstance(node, ast.ClassDef):
                    classes.append(node.name)

            return {
                "file": path,
                "imports": list(set(imports)),
                "from_imports": list({(i["module"], i["name"]): i for i in from_imports}.values()),
                "functions": list(set(functions)),
                "classes": list(set(classes))
            }

        except Exception as e:
            log_error(f"[DEPENDENCY_GRAPH] Failed: {e}")
            return self._empty(path)

    def _empty(self, path: str = "") -> dict:
        return {
            "file": path,
            "imports": [],
            "from_imports": [],
            "functions": [],
            "classes": []
        }
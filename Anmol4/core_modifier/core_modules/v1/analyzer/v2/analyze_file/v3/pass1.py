import ast


def pass1_collect(tree, current_module):
    # =========================
    # INPUT SAFETY
    # =========================
    if not isinstance(tree, ast.AST):
        return [], [], [], {}, set()

    if not isinstance(current_module, str):
        current_module = ""

    imports = []
    functions = []
    classes = []

    seen_imports = set()
    alias_map = {}
    exports = set()

    current_parts = current_module.split(".") if current_module else []

    # =========================
    # HELPER: SAFE LINENO
    # =========================
    def _safe_lineno(node):
        lineno = getattr(node, "lineno", 0)
        return lineno if isinstance(lineno, int) else 0

    # =========================
    # MAIN LOOP (TOP LEVEL ONLY)
    # =========================
    for node in getattr(tree, "body", []):
        lineno = _safe_lineno(node)

        # =========================
        # IMPORT x
        # =========================
        if isinstance(node, ast.Import):
            for alias in getattr(node, "names", []):
                name = getattr(alias, "name", None)
                if not isinstance(name, str) or not name:
                    continue

                key = (name, lineno)
                if key in seen_imports:
                    continue
                seen_imports.add(key)

                asname = getattr(alias, "asname", None)
                if isinstance(asname, str) and asname:
                    alias_map[asname] = name

                imports.append({
                    "type": "import",
                    "module": name,
                    "alias": asname if isinstance(asname, str) else None,
                    "lineno": lineno
                })

        # =========================
        # FROM x IMPORT y
        # =========================
        elif isinstance(node, ast.ImportFrom):
            base_module = node.module if isinstance(node.module, str) else ""
            level = node.level if isinstance(node.level, int) else 0

            # resolve relative imports safely
            if level > 0:
                if level > len(current_parts):
                    continue
                parent_parts = current_parts[:-level]
                module_name = ".".join(parent_parts + ([base_module] if base_module else []))
            else:
                module_name = base_module

            if not isinstance(module_name, str) or not module_name:
                continue

            names = []
            alias_dict = {}

            for a in getattr(node, "names", []):
                n = getattr(a, "name", None)
                if not isinstance(n, str) or not n:
                    continue

                names.append(n)

                asname = getattr(a, "asname", None)
                alias_key = asname if isinstance(asname, str) and asname else n

                full_name = f"{module_name}.{n}"
                alias_map[alias_key] = full_name

                if isinstance(asname, str) and asname:
                    alias_dict[n] = asname

            key = (module_name, lineno, tuple(names))
            if key in seen_imports:
                continue
            seen_imports.add(key)

            imports.append({
                "type": "from",
                "module": module_name,
                "level": level,
                "names": names,
                "alias": alias_dict,
                "lineno": lineno
            })

        # =========================
        # FUNCTIONS
        # =========================
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            name = getattr(node, "name", None)
            if isinstance(name, str) and name:
                functions.append({
                    "name": name,
                    "lineno": lineno
                })
                exports.add(name)

        # =========================
        # CLASSES
        # =========================
        elif isinstance(node, ast.ClassDef):
            name = getattr(node, "name", None)
            if isinstance(name, str) and name:
                classes.append({
                    "name": name,
                    "lineno": lineno
                })
                exports.add(name)

    return imports, functions, classes, alias_map, exports
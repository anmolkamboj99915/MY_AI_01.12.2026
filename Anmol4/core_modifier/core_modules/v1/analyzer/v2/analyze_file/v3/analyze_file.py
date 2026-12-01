import os
import ast
import traceback
from .pass1 import pass1_collect
from .pass2 import pass2_usage
from .usage import build_import_usage
from .dead_imports import find_dead_imports
from .builder import build_result


def analyze_file(file_path, current_module):
    try:
        # =========================
        # VALIDATE INPUT
        # =========================
        if not isinstance(file_path, str) or not file_path:
            return None

        if not isinstance(current_module, str):
            current_module = ""

        # =========================
        # FILE CHECK
        # =========================
        if not os.path.isfile(file_path):
            return None

        # =========================
        # READ FILE (SAFE)
        # =========================
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                source = f.read()
        except PermissionError:
            print(f"[SKIPPED - PERMISSION] {file_path}")
            return None
        except OSError as e:
            print(f"[FILE ERROR] {file_path}: {e}")
            return None
        except Exception as e:
            print(f"[ANALYZER ERROR] {file_path}: {e}")
            return None

        if not isinstance(source, str) or not source.strip():
            return None

        # =========================
        # PARSE AST
        # =========================
        try:
            tree = ast.parse(source)
        except SyntaxError as e:
            print(f"[SYNTAX ERROR] {file_path}: {e}")
            return None

        # =========================
        # PASS 1
        # =========================
        imports, functions, classes, alias_map, exports = pass1_collect(
            tree, current_module
        )

        # =========================
        # PASS 2
        # =========================
        used_names = pass2_usage(tree)

        # =========================
        # USAGE BUILD
        # =========================
        import_usage = build_import_usage(imports, used_names)

        # =========================
        # DEAD IMPORTS
        # =========================
        dead_imports = find_dead_imports(imports, import_usage)

        # =========================
        # FINAL RESULT
        # =========================
        return build_result(
            file_path=file_path,
            imports=imports,
            functions=functions,
            classes=classes,
            used_names=used_names,
            import_usage=import_usage,
            alias_map=alias_map,
            dead_imports=dead_imports,
            exports=exports
        )

    except Exception as e:
        print(f"[ANALYZER ERROR] {file_path}: {e}")
        traceback.print_exc()
        return None
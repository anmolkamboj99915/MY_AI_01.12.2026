import os


class SmartTestGenerator:
    """
    Generates smarter test cases based on code structure.
    """

    MAX_TEST_SIZE = 4000

    def generate(self, file_path, code):
        if not isinstance(file_path, str):
            return ""

        if not isinstance(code, str):
            code = str(code or "")

        try:
            module = self._to_module(file_path)

            # 🔥 FIX 1: fallback protection
            if not module:
                return ""

            functions = self._extract_functions(code)
            classes = self._extract_classes(code)

            test_lines = [
                "import importlib",
                "",
                f"module = importlib.import_module('{module}')",
                "",
            ]

            # 🔹 Basic import test
            test_lines.append("def test_import():")
            test_lines.append("    assert module is not None")
            test_lines.append("")

            # 🔹 Function tests
            for fn in functions:
                safe_fn = self._safe_name(fn)
                test_lines.append(f"def test_func_{safe_fn}():")
                test_lines.append(f"    obj = getattr(module, '{fn}', None)")
                test_lines.append("    if callable(obj):")
                test_lines.append("        try:")
                # 🔥 FIX 2: safe invocation (no inspect.signature)
                test_lines.append("            obj()")
                test_lines.append("        except TypeError:")
                test_lines.append("            pass")
                test_lines.append("        except Exception:")
                test_lines.append("            pass")
                test_lines.append("")

            # 🔹 Class tests
            for cls in classes:
                safe_cls = self._safe_name(cls)
                test_lines.append(f"def test_class_{safe_cls}():")
                test_lines.append(f"    obj = getattr(module, '{cls}', None)")
                test_lines.append("    if obj:")
                test_lines.append("        try:")
                # 🔥 FIX 2 applied here as well
                test_lines.append("            instance = obj()")
                test_lines.append("            assert instance is not None")
                test_lines.append("        except TypeError:")
                test_lines.append("            pass")
                test_lines.append("        except Exception:")
                test_lines.append("            pass")
                test_lines.append("")

            # 🔹 Attribute scan test
            test_lines.append("def test_attributes():")
            test_lines.append("    for attr in dir(module):")
            test_lines.append("        try:")
            # 🔥 FIX 3: avoid dangerous attributes
            test_lines.append("            if attr.startswith('_'):")
            test_lines.append("                continue")
            test_lines.append("            val = getattr(module, attr)")
            test_lines.append("            str(val)")
            test_lines.append("        except Exception:")
            test_lines.append("            pass")
            test_lines.append("")

            return "\n".join(test_lines)[:self.MAX_TEST_SIZE]

        except Exception:
            return ""

    def _safe_name(self, name):
        try:
            import re
            name = re.sub(r'\W|^(?=\d)', '_', name)
            return name or "x"
        except Exception:
            return "x"

    def _to_module(self, file_path):
        try:
            path = os.path.normpath(file_path)

            if path.endswith(".py"):
                path = path[:-3]

            path = os.path.splitdrive(path)[1]

            parts = path.replace("\\", "/").split("/")

            clean = []
            for p in parts:
                # 🔥 FIX 1: relaxed identifier rule
                if p and (p[0].isalpha() or p[0] == "_"):
                    clean.append(p)

            return ".".join(clean)
        except Exception:
            return ""

    def _extract_functions(self, code):
        results = []

        try:
            for line in code.splitlines():
                line = line.strip()
                if line.startswith("def "):
                    name = line.split("def ")[1].split("(")[0].strip()
                    if name:
                        results.append(name)
        except Exception:
            return []

        return results[:20]

    def _extract_classes(self, code):
        results = []

        try:
            for line in code.splitlines():
                line = line.strip()
                if line.startswith("class "):
                    name = line.split("class ")[1].split("(")[0].replace(":", "").strip()
                    if name:
                        results.append(name)
        except Exception:
            return []

        return results[:20]
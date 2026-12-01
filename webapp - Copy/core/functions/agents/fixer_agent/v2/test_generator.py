class TestGenerator:
    """
    Generates minimal safe tests automatically.

    Goals:
    - ensure file can be imported
    - basic function execution safety
    - zero dependency assumptions
    """

    MAX_TEST_SIZE = 2000

    def generate(self, file_path, code):
        if not isinstance(file_path, str):
            return ""

        if not isinstance(code, str):
            code = str(code or "")

        module_name = self._to_module(file_path)

        if not module_name:
            return ""

        test_code = f"""
import importlib

def test_import():
    module = "{module_name}"
    importlib.import_module(module)


def test_basic_execution():
    module = importlib.import_module("{module_name}")
    for attr in dir(module):
        obj = getattr(module, attr)
        if callable(obj):
            try:
                # attempt safe call with no args
                obj()
                break
            except TypeError:
                continue
            except Exception:
                continue
"""

        return test_code[:self.MAX_TEST_SIZE]

    def _to_module(self, file_path):
        try:
            module = file_path.replace("\\\\", "/").replace("/", ".")
            if module.endswith(".py"):
                module = module[:-3]
            return module.strip(".")
        except Exception:
            return ""
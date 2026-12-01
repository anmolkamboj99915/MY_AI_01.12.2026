import threading
import re


class PatternGeneralizer:
    """
    Converts concrete fixes into reusable patterns.
    """

    MAX_PATTERNS = 2000

    def __init__(self):
        self._lock = threading.Lock()
        self._patterns = []

    def generalize(self, error_context, fix):
        try:
            if not error_context or not fix:
                return None

            fix_str = self._to_str(fix)
            error_str = str(error_context).lower().strip()

            pattern = {
                "error_type": self._classify_error(error_str),
                "template": self._abstract_fix(fix_str),
                "raw": fix_str,
                "count": 1
            }

            self._store(pattern)
            return pattern

        except Exception:
            return None

    def suggest(self, error_context):
        if not isinstance(error_context, str):
            return []

        error_type = self._classify_error(error_context.lower().strip())

        counts = {}

        try:
            with self._lock:
                for p in self._patterns:
                    if p.get("error_type") == error_type:
                        tpl = p.get("template")
                        counts[tpl] = counts.get(tpl, 0) + p.get("count", 1)
        except Exception:
            return []

        ranked = sorted(counts.items(), key=lambda x: x[1], reverse=True)

        return [tpl for tpl, _ in ranked[:10]]

    def _store(self, pattern):
        try:
            key = (pattern.get("error_type"), pattern.get("template"))

            with self._lock:
                for p in self._patterns:
                    if (p.get("error_type"), p.get("template")) == key:
                        p["count"] = p.get("count", 1) + 1
                        return

                self._patterns.append(pattern)

                if len(self._patterns) > self.MAX_PATTERNS:
                    self._patterns = self._patterns[-self.MAX_PATTERNS:]
        except Exception:
            pass

    def _classify_error(self, error):
        error = error.lower()

        if "import" in error:
            return "import_error"
        if "not defined" in error:
            return "undefined_error"
        if "syntax" in error:
            return "syntax_error"
        if "type" in error:
            return "type_error"

        return "generic_error"

    def _abstract_fix(self, fix):
        try:
            # 🔒 replace string literals
            fix = re.sub(r'\".*?\"', '"<STR>"', fix)
            fix = re.sub(r"\'.*?\'", "'<STR>'", fix)

            # 🔒 replace numbers
            fix = re.sub(r"\b\d+\b", "<NUM>", fix)

            # 🔒 protect keywords + builtins
            keywords = {
                "import", "from", "def", "return", "class", "if", "else",
                "for", "while", "try", "except", "with", "as", "pass"
            }

            builtins = {
                "len", "str", "int", "list", "dict", "set", "print",
                "range", "Exception", "float", "bool", "object", "type",
                "isinstance", "enumerate", "zip", "map", "filter",
                "sum", "min", "max", "any", "all"
            }

            protected = keywords | builtins

            def replace_var(match):
                word = match.group(0)
                return word if word in protected else "<VAR>"

            fix = re.sub(r"\b[a-zA-Z_][a-zA-Z0-9_]*\b", replace_var, fix)

            # 🔒 normalize spacing
            fix = re.sub(r"\s+", " ", fix).strip()

            return fix

        except Exception:
            return fix

    def _to_str(self, fix):
        try:
            import json
            if isinstance(fix, dict):
                return json.dumps(fix, sort_keys=True)
            return str(fix)
        except Exception:
            return str(fix)
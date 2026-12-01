import keyword


class ConsistencyValidator:
    """
    Ensures cross-file consistency after fixes.
    """

    MAX_FILES = 50

    def validate(self, file_map):
        if not isinstance(file_map, dict):
            return {"success": False, "issues": ["invalid_input"]}

        try:
            issues = []

            limited_items = list(file_map.items())[:self.MAX_FILES]
            limited_map = {k: v for k, v in limited_items}

            symbols = self._collect_symbols(limited_map)
            ignore_tokens = self._ignore_tokens()

            for file_path, code in limited_map.items():
                if not isinstance(code, str):
                    continue

                file_issues = self._check_usage(code, symbols, ignore_tokens)

                for issue in file_issues:
                    issues.append({
                        "file": file_path,
                        "issue": issue
                    })

            return {
                "success": len(issues) == 0,
                "issues": issues[:50]
            }

        except Exception:
            return {"success": False, "issues": ["validator_error"]}

    def _collect_symbols(self, file_map):
        """
        Collect defined functions/classes + simple variables
        """
        symbols = set()

        for code in file_map.values():
            if not isinstance(code, str):
                continue

            for line in code.splitlines():
                line = line.strip()

                # function
                if line.startswith("def "):
                    name = line.split("def ")[1].split("(")[0].strip()
                    symbols.add(name)

                # class
                elif line.startswith("class "):
                    name = line.split("class ")[1].split("(")[0].replace(":", "").strip()
                    symbols.add(name)

                # 🔒 basic variable assignment
                elif "=" in line and not line.startswith("#"):
                    left = line.split("=")[0].strip()
                    if left.isidentifier():
                        symbols.add(left)

        return symbols

    def _check_usage(self, code, symbols, ignore_tokens):
        issues = []

        lines = code.splitlines()

        for line in lines:
            raw_line = line
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            tokens = self._extract_tokens(line)

            for token in tokens:
                if token.isidentifier():
                    if token not in symbols:
                        if token in ignore_tokens:
                            continue

                        if keyword.iskeyword(token):
                            continue

                        # 🔒 improved attribute handling
                        if "." in raw_line:
                            parts = raw_line.split(".")
                            if any(token == p.split("(")[0] for p in parts[1:]):
                                continue

                        # assignment target
                        if "=" in line and token in line.split("=")[0]:
                            continue

                        issues.append(f"possible_undefined_symbol:{token}")

        return issues[:10]

    def _extract_tokens(self, line):
        try:
            for ch in "()[]{}.,=:+-*/":
                line = line.replace(ch, " ")
            return line.split()
        except Exception:
            return []

    def _ignore_tokens(self):
        return {
            "self",
            "True",
            "False",
            "None",
            "int",
            "str",
            "list",
            "dict",
            "set",
            "len",
            "print",
            "range",
            "Exception",
            "float",
            "bool",
            "object",
            "type",
            "isinstance",
            "enumerate",
            "zip",
            "map",
            "filter",
            "sum",
            "min",
            "max",
            "any",
            "all",
        }
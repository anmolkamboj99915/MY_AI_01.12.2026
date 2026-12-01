class ContractValidator:
    """
    Validates basic interface contracts across files.
    """

    MAX_FILES = 50

    def validate(self, file_map):
        if not isinstance(file_map, dict):
            return {"success": False, "issues": ["invalid_input"]}

        try:
            limited_items = list(file_map.items())[:self.MAX_FILES]
            limited_map = {k: v for k, v in limited_items}

            definitions = self._collect_definitions(limited_map)
            issues = []

            for file_path, code in limited_map.items():
                if not isinstance(code, str):
                    continue

                file_issues = self._check_calls(code, definitions)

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

    def _collect_definitions(self, file_map):
        """
        Collect function definitions and arg ranges
        """
        definitions = {}

        for code in file_map.values():
            if not isinstance(code, str):
                continue

            for line in code.splitlines():
                line = line.strip()

                if line.startswith("def "):
                    try:
                        name_part = line.split("def ")[1]
                        name = name_part.split("(")[0].strip()

                        args_part = name_part.split("(")[1].split(")")[0]
                        args = [
                            a.strip() for a in args_part.split(",")
                            if a.strip() and a.strip() != "self"
                        ]

                        arg_len = len(args)

                        # 🔒 store min-max range
                        if name not in definitions:
                            definitions[name] = [arg_len, arg_len]
                        else:
                            definitions[name][0] = min(definitions[name][0], arg_len)
                            definitions[name][1] = max(definitions[name][1], arg_len)

                    except Exception:
                        continue

        return definitions

    def _check_calls(self, code, definitions):
        issues = []

        lines = code.splitlines()

        for line in lines:
            raw_line = line
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            for name, (min_args, max_args) in definitions.items():
                if f"{name}(" in line and not line.startswith("def "):

                    prefix = line.split(f"{name}(")[0]
                    if "." in prefix:
                        continue

                    try:
                        parts = line.split(f"{name}(")[1:]

                        for call_part in parts:
                            args_part = call_part.split(")")[0]

                            if not args_part.strip():
                                actual_args = 0
                            else:
                                depth = 0
                                arg_count = 0
                                current = ""

                                for ch in args_part:
                                    if ch == "," and depth == 0:
                                        if current.strip():
                                            arg_count += 1
                                        current = ""
                                        continue

                                    if ch in "([{":
                                        depth += 1
                                    elif ch in ")]}":
                                        depth = max(0, depth - 1)

                                    current += ch

                                if current.strip():
                                    arg_count += 1

                                actual_args = arg_count

                            # 🔒 range-based validation
                            if not (min_args <= actual_args <= max_args):
                                issues.append(
                                    f"argument_mismatch:{name} expected={min_args}-{max_args} got={actual_args}"
                                )

                    except Exception:
                        continue

        return issues[:10]
from core.functions.logging.logger import log_error


class TechDebtDetector:
    """
    Stage 24: Technical Debt Detector
    """

    def detect(self, project_files):
        try:
            if not isinstance(project_files, list):
                return []

            issues = []

            for item in project_files:
                if not isinstance(item, dict):
                    continue

                file_path = item.get("file")
                code = item.get("code")

                if not file_path or not isinstance(code, str):
                    continue

                lines = code.split("\n")

                if len(lines) > 500:
                    issues.append({
                        "file": file_path,
                        "type": "tech_debt",
                        "issue": "Large file (>500 lines)",
                        "line": None,
                        "severity": "medium"
                    })

                issues.extend(self._detect_long_functions(file_path, lines))

                comment_ratio = self._comment_ratio(lines)
                if comment_ratio > 0.4:
                    issues.append({
                        "file": file_path,
                        "type": "tech_debt",
                        "issue": "Excessive commented code",
                        "line": None,
                        "severity": "low"
                    })

                for i, line in enumerate(lines):
                    if "todo" in line.lower() or "fixme" in line.lower():
                        issues.append({
                            "file": file_path,
                            "type": "tech_debt",
                            "issue": "Unresolved TODO/FIXME",
                            "line": i + 1,
                            "severity": "low"
                        })

                issues.extend(self._detect_deep_nesting(file_path, lines))
                issues.extend(self._detect_large_try_blocks(file_path, lines))

            return issues

        except Exception as e:
            log_error(f"[STAGE24] Tech debt detection failed → {e}")
            return []

    def _detect_long_functions(self, file_path, lines):
        issues = []

        try:
            func_start = None
            indent_level = None

            for i, line in enumerate(lines):
                stripped = line.strip()

                if stripped.startswith("def "):
                    func_start = i
                    indent_level = len(line) - len(line.lstrip())

                elif func_start is not None:
                    current_indent = len(line) - len(line.lstrip())

                    if stripped and current_indent <= indent_level:
                        length = i - func_start

                        if length > 80:
                            issues.append({
                                "file": file_path,
                                "type": "tech_debt",
                                "issue": "Long function (>80 lines)",
                                "line": func_start + 1,
                                "severity": "medium"
                            })

                        func_start = None
                        indent_level = None

            return issues

        except Exception:
            return issues

    def _comment_ratio(self, lines):
        try:
            if not lines:
                return 0

            comments = 0
            for line in lines:
                if line.strip().startswith("#"):
                    comments += 1

            return comments / len(lines)

        except Exception:
            return 0

    def _detect_deep_nesting(self, file_path, lines):
        issues = []

        try:
            for i, line in enumerate(lines):
                indent = len(line) - len(line.lstrip())
                depth = indent // 4

                if depth >= 6:
                    issues.append({
                        "file": file_path,
                        "type": "tech_debt",
                        "issue": "Deep nesting (>6 levels)",
                        "line": i + 1,
                        "severity": "high"
                    })

            return issues

        except Exception:
            return issues

    def _detect_large_try_blocks(self, file_path, lines):
        issues = []

        try:
            try_start = None

            for i, line in enumerate(lines):
                stripped = line.strip()

                if stripped.startswith("try:"):
                    try_start = i

                elif try_start is not None and stripped.startswith(("except", "finally")):
                    size = i - try_start

                    if size > 50:
                        issues.append({
                            "file": file_path,
                            "type": "tech_debt",
                            "issue": "Large try block (>50 lines)",
                            "line": try_start + 1,
                            "severity": "medium"
                        })

                    try_start = None

            if try_start is not None:
                size = len(lines) - try_start
                if size > 50:
                    issues.append({
                        "file": file_path,
                        "type": "tech_debt",
                        "issue": "Large try block (>50 lines)",
                        "line": try_start + 1,
                        "severity": "medium"
                    })

            return issues

        except Exception:
            return issues
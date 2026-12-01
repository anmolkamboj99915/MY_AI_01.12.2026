import ast

from core.logger import log_error


class Formatter:
    """
    PURPOSE:
    - Clean final code output
    - Normalize formatting safely
    - Avoid breaking working code

    RULE:
    - NEVER aggressively modify logic
    - ONLY safe normalization
    """

    def run(self, code: str) -> str:
        if not code:
            return code

        original_code = code

        try:
            # ------------------ NORMALIZE LINE ENDINGS ------------------ #
            code = code.replace("\r\n", "\n").replace("\r", "\n")

            # ------------------ REMOVE TRAILING SPACES ------------------ #
            lines = [line.rstrip() for line in code.split("\n")]
            code = "\n".join(lines)

            # ------------------ ENSURE BLANK LINE AFTER GLOBALS ------------------ #
            try:
                lines = code.split("\n")
                new_lines = []

                for i, line in enumerate(lines):
                    new_lines.append(line)

                    if (
                        ("=" in line and "==" not in line and "!=" not in line and ">=" not in line and "<=" not in line)
                        and not line.strip().startswith(("def ", "class "))
                        and i + 1 < len(lines)
                        and lines[i + 1].strip().startswith("def ")
                    ):
                        # avoid duplicate blank line
                        if not new_lines or new_lines[-1].strip() != "":
                            new_lines.append("")

                code = "\n".join(new_lines)
            except Exception:
                pass
            
            # ------------------ ENSURE FINAL NEWLINE ------------------ #
            if not code.endswith("\n"):
                code += "\n"

            # ------------------ SAFE AST VALIDATION ------------------ #
            try:
                ast.parse(code)
                return code
            except Exception:
                try:
                    ast.parse(original_code)
                    return original_code
                except Exception:
                    return code

            return code

        except Exception as e:
            log_error(f"[FORMATTER] Formatting failed: {e}")
            return original_code
from core.functions.logging.logger import log_info, log_error

from .file_handler import read_file, resolve_path
from .prompt_builder import build_prompt
from .executor import call_llm
from .syntax_checker import SyntaxChecker
from .import_checker import ImportChecker
from .structure_validator import StructureValidator


class DebuggerAgent:

    def __init__(self, llm):
        self.llm = llm

        self.syntax_checker = SyntaxChecker()
        self.import_checker = ImportChecker()
        self.structure_validator = StructureValidator()

    def debug(self, project_path, errors, project_context="", request_id=None):

        if self.llm is None:
            log_error("LLM not initialized in DebuggerAgent", request_id=request_id)
            return {"diagnoses": [], "fixes": [], "errors": []}

        if not project_path or not isinstance(project_path, str):
            log_error("Invalid project_path", request_id=request_id)
            return {"diagnoses": [], "fixes": [], "errors": []}

        if not errors or not isinstance(errors, list):
            log_error("Invalid errors input to debugger", request_id=request_id)
            return {"diagnoses": [], "fixes": [], "errors": []}

        MAX_ERRORS = 20
        errors = errors[:MAX_ERRORS]

        base_context = project_context if isinstance(project_context, str) else str(project_context or "")
        base_context = base_context[:5000]

        log_info(f"Debugger started → {len(errors)} errors", request_id=request_id)

        diagnoses = []
        fixes = []
        normalized_errors = []

        for error in errors:

            if not isinstance(error, dict):
                log_error("Invalid error object in errors list", request_id=request_id)
                continue

            file_path = error.get("file")
            error_message = error.get("message", "")

            if not isinstance(file_path, str) or not file_path.strip():
                continue

            file_path = file_path.strip()

            if not isinstance(error_message, str):
                error_message = str(error_message or "")

            try:
                full_path = resolve_path(project_path, file_path)
            except Exception as e:
                log_error(f"Path resolution failed → {file_path} | {e}", request_id=request_id)
                continue

            if not full_path:
                log_error(f"Invalid resolved path → {file_path}", request_id=request_id)
                continue

            existing_code = read_file(full_path, file_path, request_id)
            if existing_code is None:
                continue

            stage1_issues = []

            try:
                stage1_issues.extend(self.syntax_checker.check(file_path, existing_code, request_id))
                stage1_issues.extend(self.import_checker.check(file_path, existing_code, request_id))
                stage1_issues.extend(self.structure_validator.check(file_path, existing_code, request_id))
            except Exception as e:
                log_error(f"Stage-1 analysis failed → {file_path} | {e}", request_id=request_id)

            seen = set()
            unique_issues = []

            priority_order = {
                "syntax_error": 1,
                "indentation_error": 1,
                "structure_error": 2,
                "structure_warning": 3,
                "import_warning": 4
            }

            for i in stage1_issues:
                key = (
                    i.get("type"),
                    str(i.get("message")).lower().strip(),
                    i.get("line")
                )
                if key not in seen:
                    seen.add(key)
                    unique_issues.append(i)

            unique_issues.sort(key=lambda x: priority_order.get(x.get("type"), 99))

            local_context = base_context

            if unique_issues:
                try:
                    hints = "\n".join(
                        f"- [{i.get('type')}] Line {i.get('line')} → {i.get('message')}"
                        for i in unique_issues[:5]
                    )
                    local_context += f"\n\nSTATIC ANALYSIS HINTS:\n{hints}"
                    local_context = local_context[:6000]
                except Exception as e:
                    log_error(f"Hint build failed → {file_path} | {e}", request_id=request_id)

            prompt = build_prompt(
                local_context,
                file_path,
                error_message,
                existing_code,
                request_id=request_id
            )

            if not prompt:
                log_error(f"Empty prompt generated → {file_path}", request_id=request_id)
                continue

            response = call_llm(self.llm, prompt, file_path, request_id)

            if response is None:
                log_error(f"Debugger LLM returned None → {file_path}", request_id=request_id)
                continue

            if not isinstance(response, str):
                response = str(response or "")

            fixed_code = response.strip()

            # ✅ FIXED extraction
            if "```" in fixed_code:
                parts = fixed_code.split("```")
                if len(parts) >= 2:
                    block = parts[1].strip()
                    if block.startswith("python"):
                        block = block[len("python"):].strip()
                    fixed_code = block

            fixed_code = fixed_code[:100000]

            if not fixed_code:
                log_error(f"Debugger returned empty fix → {file_path}", request_id=request_id)
                continue

            diagnoses.append({
                "file": file_path,
                "code": fixed_code,
                "error": error_message
            })

            fixes.append(fixed_code)
            normalized_errors.append(error_message)

            log_info(f"Debugger prepared fix → {file_path}", request_id=request_id)

        log_info(f"Debugger complete → {len(diagnoses)} diagnoses prepared", request_id=request_id)

        return {
            "diagnoses": diagnoses,
            "fixes": fixes,
            "errors": normalized_errors
        }

    def analyze_project(self, project_path, files, request_id=None):
        results = []

        if not isinstance(files, list):
            return results

        for item in files:
            if not isinstance(item, dict):
                continue

            file_path = item.get("file")
            if not file_path:
                continue

            try:
                full_path = resolve_path(project_path, file_path)
            except Exception as e:
                log_error(f"Path resolve failed → {file_path} | {e}", request_id=request_id)
                continue

            if not full_path:
                continue

            code = read_file(full_path, file_path, request_id)
            if code is None:
                continue

            try:
                results.extend(self.syntax_checker.check(file_path, code, request_id))
                results.extend(self.import_checker.check(file_path, code, request_id))
                results.extend(self.structure_validator.check(file_path, code, request_id))
            except Exception as e:
                log_error(f"Stage-1 analysis failed → {file_path} | {e}", request_id=request_id)

        return results
from memory.context_builder import ContextBuilder
from config.settings import Settings
from memory.vector_store import VectorStore
from memory.failure_store import FailureStore
import json
from core.logger import log_error, log_info
import re
import keyword


class Fixer:
    """
    PURPOSE:
    - Convert issues → structured patches using AI
    - Ensure deterministic, safe output
    - Prevent full-file rewrites
    """

    def __init__(self, ai_router):
        self.ai = ai_router
        self.context_builder = ContextBuilder(max_items=Settings.CONTEXT_ITEMS)
        self.vector = VectorStore()
        self.failures = FailureStore()

    def run(self, code: str, issues: list) -> list:
        if not issues:
            return []

        # STEP 1: RULE-BASED FIX (highest priority)
        rule_patches = self._rule_based_fix(code, issues)
        if rule_patches:
            return rule_patches

        # STEP 2: MEMORY RETRIEVAL (safe + contextual)
        issue_text = " ".join(
            str(i.get("detail", "")) if isinstance(i, dict) else str(i)
            for i in issues
        )

        memory_hit = self.vector.search(issue_text + " " + code[:200])

        if memory_hit:
            try:
                parsed = json.loads(memory_hit[0])

                if isinstance(parsed, list) and len(parsed) > 0:
                    validated = self._validate_patches(parsed, code)

                    if validated:
                        log_info("[FIXER] Using memory-based fix")
                        return validated

            except Exception:
                pass

        # STEP 3: LLM FIX
        prompt = self._build_prompt(code, issues)
        response = self.ai.generate(prompt)

        patches = self._parse_response(response, code)

        # 🔥 FILTER BAD FIXES (CRITICAL)
        is_bad = any(
            self.failures.is_bad_fix(issue, patches)
            for issue in issues
        )

        if is_bad:
            log_error("[FIXER] Skipping known bad fix")
            return []

        if not patches:
            log_error("[FIXER] Empty or invalid patches from LLM")

            # ✅ record failure BEFORE returning
            self.record_failure(issues, patches)

            fallback = self._rule_based_fix(code, issues)
            if fallback:
                return fallback

            return []

        # STEP 4: MEMORY STORE (only valid patches)
        try:
            if patches and isinstance(patches, list) and len(patches) > 0:
                try:
                    self.vector.add(json.dumps(patches))
                except Exception:
                    pass
        except Exception:
            pass
            
        return patches

    def _rule_based_fix(self, code: str, issues: list) -> list:
        issues_str = str(issues).lower()
        lines = code.splitlines()

        if "expected ':'" in issues_str:
            new_lines = []

            for line in lines:
                stripped = line.strip()
                if stripped.startswith(("def ", "if ", "for ", "while ", "class ")) and not stripped.endswith(":"):
                    new_lines.append(line + ":")
                else:
                    new_lines.append(line)

            fixed_code = "\n".join(new_lines)

            if fixed_code.strip() == code.strip():
                return []

            patches = []

            for old, new in zip(lines, new_lines):
                if old != new:
                    patches.append({
                        "type": "replace",
                        "target": old,
                        "replacement": new
                    })

            return patches

        if any(keyword_err in issues_str for keyword_err in [
            "undefined name",
            "not defined",
            "name '",
            "nameerror",
            "referenced before assignment",
            "undefined variable",
            "is not defined"
        ]):

            defined_vars = set()
            new_lines = []

            for line in lines:
                stripped = line.strip()

                if "=" in line and not stripped.startswith(("if ", "for ", "while ", "def ", "class ")):
                    var = line.split("=")[0].strip()
                    if var.isidentifier():
                        defined_vars.add(var)

                if "print(" in line:
                    matches = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_]*\b", line)

                    for var in matches:
                        if (
                            var not in defined_vars
                            and var not in ("print",)
                            and not keyword.iskeyword(var)
                            and not var.startswith("_")
                            and var not in dir(__builtins__)
                        ):
                            if f".{var}" in line:
                                continue

                            if var not in defined_vars:
                                new_lines.append(f"{var} = None")
                                defined_vars.add(var)

                new_lines.append(line)

            fixed_code = "\n".join(new_lines)

            if fixed_code.strip() == code.strip():
                return []

            patches = []

            # detect inserted variables separately
            insertions = []
            i = 0
            j = 0

            while i < len(lines) and j < len(new_lines):
                if lines[i] == new_lines[j]:
                    i += 1
                    j += 1
                else:
                    # inserted line (like x = None)
                    if new_lines[j].strip().endswith("= None"):
                        insertions.append(new_lines[j])
                        j += 1
                    else:
                        patches.append({
                            "type": "replace",
                            "target": lines[i],
                            "replacement": new_lines[j]
                        })
                        i += 1
                        j += 1
                        
            while j < len(new_lines):
                if new_lines[j].strip().endswith("= None"):
                    insertions.append(new_lines[j])
                j += 1
                
            # handle insertions cleanly
            if insertions and lines:
                # ✅ get first NON-EMPTY line
                target_line = next((l.strip() for l in lines if l.strip()), "")

                if not target_line:
                    return []  # safety

                patches.insert(0, {
                    "type": "insert_before",
                    "target": target_line,
                    "content": "\n".join(insertions) + "\n"
                })

            return patches

        if "indentation" in issues_str:
            fixed = []
            indent_level = 0

            for line in lines:
                stripped = line.strip()

                if stripped.endswith(":"):
                    fixed.append("    " * indent_level + stripped)
                    indent_level += 1
                else:
                    fixed.append("    " * indent_level + stripped)

            fixed_code = "\n".join(fixed)

            if fixed_code.strip() == code.strip():
                return []

            patches = []

            for old, new in zip(lines, fixed):
                if old != new:
                    patches.append({
                        "type": "replace",
                        "target": old,
                        "replacement": new
                    })

            return patches

        return []

    def _build_prompt(self, code: str, issues: list) -> str:
        context = ""

        if Settings.ENABLE_MEMORY:
            context = self.context_builder.build()

        return f"""
You are a STRICT Python code repair engine.

CRITICAL RULES:
- Fix ONLY runtime/syntax issues
- DO NOT add new libraries
- DO NOT import anything new
- DO NOT rewrite entire file
- ONLY minimal fixes

OUTPUT RULES:
- Output ONLY valid JSON
- NO explanation
- NO markdown

PATCH FORMAT:
[
    {{
        "type": "replace",
        "target": "<exact substring>",
        "replacement": "<fixed version>"
    }}
]

{f"PAST FIX CONTEXT:\n{context}" if context else ""}

CODE:
{code}

ISSUES:
{issues}
"""

    def _parse_response(self, response: str, code: str) -> list:
        if not response:
            return []

        try:
            response = re.sub(r"```.*?```", "", response, flags=re.DOTALL).strip()

            try:
                data = json.loads(response)

                if isinstance(data, list) and len(data) > 0:
                    return self._validate_patches(data, code)

                elif isinstance(data, dict):
                    return self._validate_patches([data], code)

            except Exception:
                pass

            matches = re.findall(r"\[[\s\S]*?\]", response)

            for m in matches:
                try:
                    data = json.loads(m)

                    if isinstance(data, list) and len(data) > 0:
                        return self._validate_patches(data, code)

                except Exception:
                    continue

            return []

        except Exception as e:
            log_error(f"[FIXER] Parsing failed: {e}")

        return []

    def _validate_patches(self, patches: list, code: str) -> list:
        valid = []

        for patch in patches:
            try:
                p_type = str(patch.get("type", "")).strip().lower()
                target = patch.get("target")

                # ------------------ AST PATCHES (NO TARGET REQUIRED) ------------------ #
                if p_type in ("safe_division", "wrap_loop_safe"):
                    valid.append(patch)
                    continue

                if p_type == "insert_global":
                    if isinstance(patch.get("code"), str):
                        valid.append(patch)
                    continue

                # ------------------ TARGET REQUIRED BELOW ------------------ #
                if not isinstance(target, str) or not target.strip():
                    continue

                # ------------------ RENAME PATCHES ------------------ #
                if p_type in ("rename_function", "rename_variable"):
                    if isinstance(patch.get("replacement"), str):
                        valid.append(patch)
                    continue

                # ------------------ AST FUNCTION PATCHES ------------------ #
                if p_type in (
                    "insert_at_top",
                    "insert_before_return",
                    "ensure_return",
                    "wrap_try_except"
                ):
                    valid.append(patch)
                    continue

                # ------------------ STRING PATCHES ------------------ #
                normalized_target = target.strip()

                if target not in code:
                    matches = [
                        line for line in code.splitlines()
                        if normalized_target.lower() == line.strip().lower()
                    ]

                    if len(matches) == 1:
                        patch = {**patch, "target": matches[0]}
                    else:
                        continue

                if p_type == "replace":
                    replacement = patch.get("replacement")

                    if isinstance(replacement, str) and replacement.strip():
                        if target.strip() != code.strip():
                            valid.append(patch)

                elif p_type in ("insert_after", "insert_before"):
                    content = patch.get("content")

                    if isinstance(content, str) and content.strip():
                        valid.append(patch)

            except Exception:
                continue

        return valid
    
    def record_failure(self, issues, patches):
        try:
            for issue in issues:
                self.failures.add(issue, patches)
        except Exception:
            pass
from core.functions.logging.logger import log_error


class FixGenerator:
    """
    Stage-3: Fix Suggestion Engine
    """

    def __init__(self):
        pass

    def generate(self, errors):
        fixes = []

        if not isinstance(errors, list):
            return fixes

        seen = set()

        for err in errors:
            try:
                if not isinstance(err, dict):
                    continue

                file_path = err.get("file")
                message = str(err.get("message") or "")
                err_type = err.get("type")
                line = err.get("line")

                if not file_path:
                    continue

                key = (file_path, err_type, message.lower())
                if key in seen:
                    continue
                seen.add(key)

                fix = None
                confidence = 50
                action = "modify"

                msg_lower = message.lower()
                root_cause = str(err.get("root_cause") or "").lower()

                # ---------------- ROOT CAUSE DRIVEN ----------------

                if "missing dependency import" in root_cause:
                    name = root_cause.split(":")[-1].strip()
                    if name:
                        fix = f"import {name}"
                        action = "add_import"
                        confidence = 95

                elif "none" in root_cause:
                    fix = "Ensure variable is initialized properly (avoid None usage)"
                    confidence = 85

                elif "invalid attribute access" in root_cause:
                    fix = "Fix object attribute access (ensure attribute exists)"
                    confidence = 80

                elif "type mismatch" in root_cause:
                    fix = "Fix incompatible type operation"
                    confidence = 80

                elif "invalid python syntax" in root_cause:
                    fix = "Fix syntax structure (brackets, indentation, statements)"
                    confidence = 85

                # ---------------- FALLBACK ----------------

                elif err_type == "syntax_error":
                    fix = "Fix syntax error in code (check brackets, quotes, structure)"
                    confidence = 70

                elif err_type == "indentation_error":
                    fix = "Fix indentation to match Python block structure"
                    confidence = 80

                # ---------------- IMPORT ----------------
                elif "missing import" in msg_lower:
                    name = self._extract_name(message)
                    if name:
                        fix = f"Add import statement: import {name}"
                        action = "add_import"
                        confidence = 90

                elif err_type == "import_warning":
                    name = self._extract_name(message)
                    if name:
                        fix = f"Verify and possibly add import: {name}"
                        confidence = 60

                # ---------------- STRUCTURE ----------------
                elif err_type == "structure_error":
                    fix = "Add required code implementation to empty file"
                    action = "add_code"
                    confidence = 60

                elif err_type == "structure_warning":
                    fix = "Add meaningful functions or classes"
                    confidence = 50

                # ---------------- SEMANTIC ----------------
                elif "async function" in msg_lower:
                    fix = "Add await inside async function or remove async keyword"
                    confidence = 75

                elif "never used" in msg_lower:
                    fix = "Remove unused variable/function or use it properly"
                    confidence = 55

                # ---------------- FEATURE ----------------
                elif err_type == "feature_error":
                    fix = "Implement missing feature logic as per requirements"
                    action = "implement_feature"
                    confidence = 65

                # ---------------- DEPENDENCY ----------------
                elif err_type == "dependency_error":
                    name = self._extract_name(message)
                    if name:
                        fix = f"Create or correct module '{name}' and its import path"
                        action = "fix_dependency"
                        confidence = 85

                # ---------------- DEFAULT ----------------
                if not fix:
                    fix = "Review code and resolve issue"
                    confidence = 30

                fixes.append({
                    "file": file_path,
                    "line": line,
                    "fix": fix,
                    "type": err_type,
                    "action": action,
                    "confidence": confidence
                })

            except Exception as e:
                log_error(f"[FIX_GENERATOR] Failed → {e}")

        fixes.sort(key=lambda x: x.get("confidence", 0), reverse=True)

        return fixes

    # -------------------------
    # HELPERS
    # -------------------------

    def _extract_name(self, message):
        try:
            msg = message.lower()

            if ":" in msg:
                part = msg.split(":")[-1].strip()
            else:
                part = msg

            clean = part.replace("'", "").replace('"', "").strip()
            tokens = clean.split()

            return tokens[0] if tokens else ""

        except Exception:
            return ""
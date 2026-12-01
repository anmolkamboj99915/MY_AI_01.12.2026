from copy import deepcopy
from core.functions.logging.logger import log_error


class ConfidenceScorer:
    """
    Stage-3: Confidence Scoring Engine
    """

    def score(self, fixes, errors=None):

        if not isinstance(fixes, list):
            return []

        updated = []

        for fix in fixes:
            try:
                if not isinstance(fix, dict):
                    continue

                # 🔥 avoid mutation
                new_fix = deepcopy(fix)

                base_conf = new_fix.get("confidence", 50)
                fix_code = str(new_fix.get("fix") or "")
                err_type = str(new_fix.get("type") or "")
                action = str(new_fix.get("action") or "")

                # ✅ FIX 1: safe conversion
                try:
                    score = int(float(base_conf))
                except Exception:
                    score = 50

                code = fix_code.strip().lower()

                # ---------------- BOOST RULES ----------------

                if any(k in code for k in ["import ", "def ", "class ", "return ", "="]):
                    score += 15

                if action in ("add_import", "fix_dependency"):
                    score += 20

                elif action in ("add_code", "implement_feature"):
                    score += 10

                if err_type in ("import_warning", "dependency_error"):
                    score += 10

                if err_type == "syntax_error":
                    score += 5

                # ---------------- PENALTY RULES ----------------

                if any(x in code for x in [
                    "review", "fix manually", "resolve issue", "check code"
                ]):
                    score -= 25

                if len(code) < 8:
                    score -= 15

                if code.startswith("#"):
                    score -= 10

                if not code or code in ("fix", "update"):
                    score -= 20

                # ---------------- ALIGN WITH ERROR CONTEXT ----------------
                if isinstance(errors, list):
                    # ✅ FIX 2: normalized + safe
                    err_type_norm = err_type.lower().strip()

                    for err in errors:
                        if not isinstance(err, dict):
                            continue

                        e_type = str(err.get("type") or "").lower().strip()
                        if e_type == err_type_norm:
                            score += 5
                            break

                # ---------------- CLAMP ----------------
                score = max(0, min(100, score))

                new_fix["confidence"] = score
                updated.append(new_fix)

            except Exception as e:
                log_error(f"[CONFIDENCE_SCORER] Failed → {e}")
                updated.append(fix)

        # 🔥 sort by confidence
        updated.sort(key=lambda x: x.get("confidence", 0), reverse=True)

        return updated
from core.functions.logging.logger import log_error


class CodeOptimizer:
    """
    Stage 24: Code Optimizer

    Works AFTER fixes are generated.

    Responsibilities:
    - Clean redundant fixes
    - Merge compatible fixes
    - Remove low-impact noise
    - Improve readability of patches
    - Keep system SAFE (non-destructive)

    ⚠️ Never rewrites full file
    ⚠️ Never modifies original code directly
    """

    def optimize(self, fixes):
        if not isinstance(fixes, list):
            return []

        try:
            fixes = self._deduplicate(fixes)
            fixes = self._remove_low_value(fixes)
            fixes = self._merge_compatible(fixes)
            fixes = self._normalize_format(fixes)

            return fixes

        except Exception as e:
            log_error(f"[STAGE24] Optimization failed → {e}")
            return fixes

    # ----------------------------------------
    # Remove duplicate fixes
    # ----------------------------------------
    def _deduplicate(self, fixes):
        seen = set()
        unique = []

        for f in fixes:
            if not isinstance(f, dict):
                continue

            key = (
                f.get("file"),
                str(f.get("fix")).strip(),
                f.get("type")
            )

            if key not in seen:
                seen.add(key)
                unique.append(f)

        return unique

    # ----------------------------------------
    # Remove low-value fixes
    # ----------------------------------------
    def _remove_low_value(self, fixes):
        result = []

        for f in fixes:
            confidence = f.get("confidence", 0)
            risk = f.get("risk_score", 0)

            # Drop useless fixes
            if confidence < 40:
                continue

            # Drop very risky + low confidence
            if risk > 0.8 and confidence < 70:
                continue

            result.append(f)

        return result

    # ----------------------------------------
    # Merge compatible fixes (same file)
    # ----------------------------------------
    def _merge_compatible(self, fixes):
        merged = {}
        
        for f in fixes:
            file_path = f.get("file")

            if not file_path:
                continue

            entry = merged.setdefault(file_path, [])

            entry.append(f)

        final = []

        for file_path, group in merged.items():
            if len(group) == 1:
                final.append(group[0])
                continue

            try:
                combined_code = []

                for g in group:
                    fix_code = g.get("fix")
                    if isinstance(fix_code, str):
                        combined_code.append(fix_code.strip())

                best = max(group, key=lambda x: x.get("confidence", 0))

                merged_fix = dict(best)  # preserve metadata

                merged_fix["fix"] = "\n".join(combined_code)
                merged_fix["type"] = "merged_fix"
                merged_fix["confidence"] = max(g.get("confidence", 0) for g in group)
                merged_fix["action"] = merged_fix.get("action", "modify")

                final.append(merged_fix)

            except Exception:
                # fallback → keep originals
                final.extend(group)

        return final

    # ----------------------------------------
    # Normalize structure
    # ----------------------------------------
    def _normalize_format(self, fixes):
        normalized = []

        for f in fixes:
            if not isinstance(f, dict):
                continue

            f.setdefault("action", "modify")
            f.setdefault("type", "optimized_fix")
            f.setdefault("confidence", 50)

            # ensure string fix
            if not isinstance(f.get("fix"), str):
                continue

            normalized.append(f)

        return normalized
import json


class ConflictResolver:
    """
    Resolves conflicts between multiple fixes.
    - Removes duplicates
    - Orders fixes by priority
    - Ensures stable execution order
    """

    PRIORITY_ORDER = [
        "syntax_fix",
        "import_fix",
        "replace_code",
        "add_code",
        "delete_code",
        "refactor"
    ]

    def resolve(self, fixes):
        """
        :param fixes: list of structured fix dicts
        :return: ordered + deduplicated fixes
        """
        if not isinstance(fixes, list):
            return []

        # Step 1 — Normalize & filter invalid
        normalized = []
        seen = set()

        for fix in fixes:
            # ✅ normalize string fixes with metadata
            if isinstance(fix, str):
                fix = {
                    "type": "replace_code",
                    "content": fix,
                    "confidence": 0.1,
                    "source": "string_input"
                }

            if not isinstance(fix, dict):
                continue

            fix_type = fix.get("type")

            if not isinstance(fix_type, str) or not fix_type:
                continue

            # ✅ normalize type for system-wide consistency
            fix_type = fix_type.strip().lower()
            fix["type"] = fix_type

            # ✅ skip invalid empty fixes (except delete)
            if not fix.get("content") and fix_type != "delete_code":
                continue

            # ✅ strong dedup key (preserves structure)
            try:
                key_payload = {
                    "type": fix_type,
                    "content": fix.get("content"),
                    "target": fix.get("target"),
                    "line": fix.get("line"),
                    "position": fix.get("position")
                }
                key = json.dumps(key_payload, sort_keys=True, default=str)
            except Exception:
                key = str(fix)

            if key in seen:
                continue

            seen.add(key)
            normalized.append(fix)

        # Step 2 — Sort by priority + confidence + stability
        def priority_index(fix):
            fix_type = fix.get("type")

            if fix_type in self.PRIORITY_ORDER:
                base = self.PRIORITY_ORDER.index(fix_type)

                # ✅ boost high-confidence fixes
                confidence = fix.get("confidence")
                if isinstance(confidence, (int, float)):
                    return base - min(0.5, confidence * 0.1)

                return base

            # 🔒 stable fallback ordering
            return len(self.PRIORITY_ORDER) + sum(ord(c) for c in fix_type) % 100

        try:
            normalized.sort(
                key=lambda f: (
                    priority_index(f),
                    -float(f.get("confidence", 0)) if isinstance(f.get("confidence"), (int, float)) else 0,
                    len(str(f.get("content", "")))
                )
            )
        except Exception:
            return normalized[:100]  # 🔒 safety fallback

        return normalized[:200]  # ✅ aligned system cap
import hashlib
from collections import Counter


class DiffTracker:
    """
    Tracks before/after changes safely.
    - Generates diff summary
    - Computes hashes
    - Enables rollback comparison
    """

    def _hash(self, content):
        try:
            if not isinstance(content, str):
                content = str(content or "")
            return hashlib.sha256(content.encode("utf-8")).hexdigest()
        except Exception:
            return None

    def track(self, before, after):
        """
        :param before: original code
        :param after: modified code
        :return: diff metadata dict
        """
        if not isinstance(before, str):
            before = str(before or "")
        if not isinstance(after, str):
            after = str(after or "")
        
        # 🔒 fast path for identical content
        if before == after:
            return {
                "before_hash": self._hash(before),
                "after_hash": self._hash(after),
                "added_lines": [],
                "removed_lines": [],
                "change_size": 0,
                "changed": False,
                "is_changed": False,              # ✅ added
                "lines_changed": 0,               # ✅ added
                "diff_size": 0,                   # ✅ added
                "added_count": 0,                 # ✅ added
                "removed_count": 0                # ✅ added
            }

        before_lines = before.splitlines()[:50000]
        after_lines = after.splitlines()[:50000]

        # ✅ safety trim (memory protection)
        before_lines = [l[:1000] for l in before_lines]
        after_lines = [l[:1000] for l in after_lines]

        added = []
        removed = []

        # 🔒 preserve order + duplicates
        before_counter = Counter(before_lines)
        after_counter = Counter(after_lines)

        for line, count in after_counter.items():
            diff = count - before_counter.get(line, 0)
            if diff > 0:
                added.extend([line] * diff)

        for line, count in before_counter.items():
            diff = count - after_counter.get(line, 0)
            if diff > 0:
                removed.extend([line] * diff)

        return {
            "before_hash": self._hash(before) or "",
            "after_hash": self._hash(after) or "",
            "added_lines": added[:200],   # cap for safety
            "removed_lines": removed[:200],

            # ✅ alignment fields (critical)
            "added_count": len(added),
            "removed_count": len(removed),
            "lines_changed": len(added) + len(removed),
            "diff_size": len(added) + len(removed),

            "change_size": min(1000000, len(added) + len(removed)),

            # ✅ compatibility
            "changed": before != after,
            "is_changed": before != after
        }
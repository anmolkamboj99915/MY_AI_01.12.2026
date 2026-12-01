class ContextRetriever:
    """
    Retrieves relevant past context for a given error.
    """

    MAX_RESULTS = 10

    def retrieve(self, error_context, memory_adapter, long_memory=None):
        # 🔒 preserve original + normalized
        if not isinstance(error_context, str):
            error_context = str(error_context or "")

        raw_context = error_context
        normalized_context = error_context.lower().strip()

        results = []

        try:
            # 🔹 Short-term memory
            if memory_adapter and hasattr(memory_adapter, "memory"):
                memory = memory_adapter.memory

                if hasattr(memory, "find_similar") and callable(memory.find_similar):
                    try:
                        matches = memory.find_similar(raw_context) or []
                        for m in matches:
                            fix = m.get("fix")
                            if isinstance(fix, str) and fix.strip():
                                results.append({
                                    "type": "recent_fix",
                                    "value": fix.strip()
                                })
                    except Exception:
                        pass

            # 🔹 Long-term memory
            if long_memory and hasattr(long_memory, "suggest") and callable(getattr(long_memory, "suggest", None)):
                try:
                    patterns = long_memory.suggest(normalized_context) or []
                    for p in patterns:
                        if isinstance(p, str) and p.strip():
                            results.append({
                                "type": "strategy",
                                "value": p.strip()
                            })
                except Exception:
                    pass

            # 🔒 deduplicate by VALUE (stronger signal)
            seen = set()
            unique = []

            for r in results:
                try:
                    key = str(r.get("value"))
                except Exception:
                    key = str(r)

                if key in seen:
                    continue

                seen.add(key)
                unique.append(r)

            return unique[:self.MAX_RESULTS]

        except Exception:
            return []
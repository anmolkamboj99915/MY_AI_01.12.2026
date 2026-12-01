from core.functions.logging.logger import log_info, log_error


class FusionEngine:
    """
    Intelligence Fusion Engine

    Responsible for:
    - Combining multiple intelligence sources
    - Deduplicating insights
    - Structuring output for prompt injection
    """

    def __init__(self):
        pass

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _extract_list(self, data):
        """
        Recursively extract string insights from nested structures
        """
        results = []

        if isinstance(data, dict):
            for value in data.values():
                results.extend(self._extract_list(value))

        elif isinstance(data, list):
            for item in data:
                results.extend(self._extract_list(item))

        elif isinstance(data, str):
            results.append(data)

        return results

    def _normalize(self, text):
        if not isinstance(text, str):
            return ""
        return text.strip().lower()

    # ---------------------------
    # MAIN FUSION
    # ---------------------------

    def combine(self, sources):
        try:
            if not isinstance(sources, dict):
                log_error("[FUSION_ENGINE] Invalid sources input")
                return {}

            fused = {}

            for source_name, data in sources.items():
                if not data:
                    continue

                extracted = self._extract_list(data)

                if not extracted:
                    continue
                
                local_seen = set()
                clean = []

                for item in extracted:
                    norm = self._normalize(item)

                    if not norm or norm in local_seen:
                        continue

                    local_seen.add(norm)
                    clean.append(item.strip())

                if clean:
                    fused[source_name] = clean[:10]

            if not fused:
                return {}

            log_info("[FUSION_ENGINE] Intelligence fused")

            return fused

        except Exception as e:
            log_error(f"[FUSION_ENGINE] Failed → {e}")
            return {}
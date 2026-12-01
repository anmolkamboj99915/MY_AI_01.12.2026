from core.functions.knowledge.Scripts.retriever import retrieve
from core.functions.logging.logger import log_info, log_error


class MultiSourceRetriever:
    """
    Stage 9 — Multi-Source Retrieval Engine

    Responsibilities:
    - unify ALL retrieval calls
    - handle multiple techs + sources
    - avoid duplicate retrieval
    - return clean chunk list

    RULES:
    - NO retry loops
    - NO fallback logic
    - NO ranking here
    """

    def run(self, query, techs, sources):
        if not isinstance(query, str):
            query = str(query or "")

        if isinstance(techs, set):
            techs = sorted(list(techs))
        elif isinstance(techs, (list, tuple)):
            techs = list(techs)
        else:
            techs = []

        if isinstance(sources, set):
            sources = sorted(list(sources))
        elif isinstance(sources, (list, tuple)):
            sources = list(sources)
        else:
            sources = []

        collected_chunks = []
        seen = set()

        try:
            # ---------------------------
            # 1. TECH-SPECIFIC RETRIEVAL
            # ---------------------------
            for tech in techs:
                try:
                    result = retrieve(query, tech=tech)

                    items = []

                    if isinstance(result, str):
                        items = [result]
                    elif isinstance(result, (list, tuple, set)):
                        items = list(result)
                    elif hasattr(result, "__iter__") and not isinstance(result, (str, bytes)):
                        try:
                            items = list(result)
                        except Exception:
                            items = []

                    for item in items:
                        if not isinstance(item, str):
                            item = str(item or "")

                        cleaned = item.strip()
                        if not cleaned:
                            continue

                        # filter ONLY short navigation junk (safe fix)
                        lower = cleaned.lower()

                        if len(cleaned) < 120:
                            noise_hits = sum(
                                1 for n in [
                                    "previous topic",
                                    "next topic",
                                    "navigation",
                                    "show source",
                                    "report a bug",
                                    "theme auto"
                                ] if n in lower
                            )

                            if noise_hits >= 3:
                                continue

                        key = cleaned.lower()

                        if key not in seen:
                            seen.add(key)
                            collected_chunks.append(cleaned)

                except Exception as e:
                    log_error(f"[RETRIEVER] tech={tech} failed → {e}")

            # ---------------------------
            # 2. GENERIC / SOURCE-BASED RETRIEVAL
            # ---------------------------
            # Always allow ONE generic retrieval (controlled, no duplication)
            normalized_sources = []

            for s in sources:
                if isinstance(s, str):
                    normalized_sources.append(s.lower())

            if "internal" in normalized_sources or not techs:
                try:
                    result = retrieve(query)

                    items = []

                    if isinstance(result, str):
                        items = [result]
                    elif isinstance(result, (list, tuple, set)):
                        items = list(result)
                    elif hasattr(result, "__iter__") and not isinstance(result, (str, bytes)):
                        try:
                            items = list(result)
                        except Exception:
                            items = []

                    for item in items:
                        if not isinstance(item, str):
                            item = str(item or "")

                        cleaned = item.strip()
                        if not cleaned:
                            continue

                        # filter ONLY short navigation junk (safe fix)
                        lower = cleaned.lower()

                        # filter ONLY if chunk is small AND dominated by navigation noise
                        if len(cleaned) < 120:
                            noise_hits = sum(
                                1 for n in [
                                    "previous topic",
                                    "next topic",
                                    "navigation",
                                    "show source",
                                    "report a bug",
                                    "theme auto"
                                ] if n in lower
                            )

                            if noise_hits >= 3:
                                continue

                        key = cleaned.lower()

                        if key not in seen:
                            seen.add(key)
                            collected_chunks.append(cleaned)

                except Exception as e:
                    log_error(f"[RETRIEVER] generic failed → {e}")

            # ---------------------------
            # FINAL
            # ---------------------------
            log_info(f"[RETRIEVER] chunks={len(collected_chunks)}")

            return collected_chunks

        except Exception as e:
            log_error(f"[RETRIEVER] Failed → {e}")
            return []
        
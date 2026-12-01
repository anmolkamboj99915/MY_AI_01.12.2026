from core.functions.logging.logger import log_info


class KnowledgeGraph:
    """
    Stage 18 — Knowledge Graph (Lightweight, On-the-Fly)

    Purpose:
    - extract relationships between concepts inside chunks
    - enrich chunks with structured signals
    - prepare system for:
        • multi-hop retrieval (Stage 23)
        • reasoning layers
        • graph persistence (future)

    IMPORTANT RULES:
    - NO retrieval
    - NO ranking
    - NO persistence (for now)
    - NO heavy parsing (keep fast)
    """

    # ----------------------------------------
    # SIMPLE RELATION PATTERNS
    # ----------------------------------------
    RELATION_PATTERNS = [
        (" is ", "definition"),
        (" refers to ", "definition"),
        (" used for ", "usage"),
        (" used to ", "usage"),
        (" consists of ", "composition"),
        (" part of ", "composition"),
        (" depends on ", "dependency"),
        (" requires ", "dependency"),
    ]

    def enrich(self, chunks, techs=None):
        if not isinstance(chunks, (list, tuple)):
            return []

        enriched = []

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            enriched.append(text)

            relations = self._extract_relations(text)

            if relations:
                relation_block = self._format_relations(relations)
                if relation_block:
                    enriched.append(relation_block)

        try:
            log_info(f"[KNOWLEDGE_GRAPH] enriched={len(enriched)}")
        except Exception:
            pass

        return enriched

    # ----------------------------------------
    # HELPERS
    # ----------------------------------------

    def _extract_relations(self, text):
        """
        Extract simple subject → relation → object triples
        """

        lowered = text.lower()
        relations = []

        for pattern, rel_type in self.RELATION_PATTERNS:
            if pattern in lowered:
                parts = lowered.split(pattern)

                if len(parts) >= 2:
                    left = parts[0].strip()
                    right = parts[1].strip()

                    if left and right:
                        relations.append({
                            "subject": left[:60],
                            "relation": rel_type,
                            "object": right[:60],
                        })

        return relations

    def _format_relations(self, relations):
        """
        Convert relations into compact readable hints
        """

        if not relations:
            return ""

        lines = []

        for r in relations[:3]:  # limit to avoid noise
            lines.append(
                f"[{r['subject']} → {r['relation']} → {r['object']}]"
            )

        return "\n".join(lines)
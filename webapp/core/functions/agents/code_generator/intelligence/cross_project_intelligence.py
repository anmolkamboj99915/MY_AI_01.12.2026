from core.functions.logging.logger import log_info, log_error

try:
    from .global_learning_registry import GlobalLearningRegistry
except Exception:
    GlobalLearningRegistry = None


class CrossProjectIntelligence:
    """
    Stage-7: Cross Project Intelligence Engine

    PURPOSE:
    - Learn from ALL projects
    - Share patterns globally
    - Provide smarter context for generation
    - Enable system-wide evolution

    DESIGN:
    - Read-heavy, safe, non-blocking
    - No external dependency requirement
    - Fallback-safe (never breaks generation)
    """

    def __init__(self):
        try:
            self.registry = GlobalLearningRegistry() if GlobalLearningRegistry else None
        except Exception as e:
            log_error(f"[CPI] Registry init failed → {e}")
            self.registry = None

    # -----------------------------
    # SAFETY HELPERS
    # -----------------------------

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _normalize(self, items):
        return [
            str(i).lower().strip()
            for i in items
            if isinstance(i, str) and i.strip()
        ]

    def _deduplicate(self, items):
        seen = set()
        result = []
        for item in items:
            key = str(item).lower().strip()
            if key and key not in seen:
                seen.add(key)
                result.append(item)
        return result

    def _semantic_search(self, query, limit=10):
        try:
            if not self.registry or not hasattr(self.registry, "semantic_search"):
                return []

            limit = max(int(limit), 1)
            results = self.registry.semantic_search(query, limit=limit)

            if not isinstance(results, list):
                return []

            return [
                str(r.get("content")).strip()
                for r in results
                if isinstance(r, dict) and r.get("content")
            ]

        except Exception as e:
            log_error(f"[CPI] Semantic search failed → {e}")
            return []
    
    # -----------------------------
    # INGEST LEARNING (WRITE)
    # -----------------------------

    def ingest_project_learning(self, project_name, learning_items):
        """
        Store learning from a project globally
        """
        if not self.registry:
            return

        try:
            items = self._safe_list(learning_items)
            if not items:
                return

            for item in items:
                if not isinstance(item, dict):
                    continue

                content = str(item.get("content") or "").strip()
                if not content:
                    continue
                ltype = str(item.get("type") or "").strip().lower()

                if ltype not in ["pattern", "improvement", "suggestion", "issue", "mistake", "error", "fix"]:
                    continue
                
                file = str(item.get("file") or "").strip()

                if not content:
                    continue

                if callable(getattr(self.registry, "store", None)):
                    self.registry.store({
                        "project": project_name,
                        "content": content,
                        "type": ltype,
                        "file": file,
                        "source": item.get("source", "unknown")
                    })

            log_info(f"[CPI] Learning ingested → {project_name} ({len(items)})")

        except Exception as e:
            log_error(f"[CPI] Ingest failed → {e}")

    # -----------------------------
    # GLOBAL PATTERN FETCH
    # -----------------------------

    def get_global_patterns(self, features=None, limit=10):
        """
        Fetch patterns learned across ALL projects
        """
        if not self.registry:
            return []

        try:
            features = self._normalize(features or [])

            if not callable(getattr(self.registry, "fetch", None)):
                return []
            safe_limit = limit if isinstance(limit, int) and limit > 0 else 10
            data = self.registry.fetch(limit=safe_limit * 2)
            data = self._safe_list(data)

            patterns = []
            
            # 🔥 SEMANTIC PATTERNS (NEW)
            semantic_patterns = []
            try:
                if features:
                    query = " ".join(features)
                    semantic_patterns = self._semantic_search(query, limit=limit)
            except Exception as e:
                log_error(f"[CPI] Semantic pattern fetch failed → {e}")

            for item in data:
                if not isinstance(item, dict):
                    continue

                content = str(item.get("content") or "").strip()
                if not content:
                    continue
                ltype = str(item.get("type") or "").lower()

                if ltype not in ["pattern", "improvement", "suggestion"]:
                    continue

                if not features:
                    patterns.append(content)
                    continue

                content_lower = content.lower()
                if any(f in content_lower for f in features):
                    patterns.append(content)

            # 🔥 MERGE semantic + keyword
            patterns.extend(semantic_patterns)
            patterns = self._deduplicate(patterns)

            return patterns[:limit]

        except Exception as e:
            log_error(f"[CPI] Pattern fetch failed → {e}")
            return []

    # -----------------------------
    # GLOBAL MISTAKE FETCH
    # -----------------------------

    def get_global_mistakes(self, limit=10):
        """
        Fetch common mistakes across projects
        """
        if not self.registry:
            return []

        try:
            if not callable(getattr(self.registry, "fetch", None)):
                return []
            safe_limit = limit if isinstance(limit, int) and limit > 0 else 10
            data = self.registry.fetch(limit=safe_limit * 2)
            data = self._safe_list(data)

            mistakes = []
            
            # 🔥 SEMANTIC MISTAKES (NEW)
            semantic_mistakes = []
            try:
                semantic_mistakes = self._semantic_search("common errors bugs failures", limit=limit)
            except Exception as e:
                log_error(f"[CPI] Semantic mistake fetch failed → {e}")

            for item in data:
                if not isinstance(item, dict):
                    continue

                ltype = str(item.get("type") or "").lower()
                content = str(item.get("content") or "").strip()
                if not content:
                    continue

                if ltype in ["issue", "mistake", "error"]:
                    mistakes.append(content)

            # 🔥 MERGE semantic + keyword
            mistakes = mistakes + semantic_mistakes
            mistakes = self._deduplicate(mistakes)

            return mistakes[:limit]

        except Exception as e:
            log_error(f"[CPI] Mistake fetch failed → {e}")
            return []

    # -----------------------------
    # CONTEXT BUILDER (READ)
    # -----------------------------

    def build_global_context(self, features=None):
        """
        Build global intelligence block for prompt
        """
        try:
            patterns = self.get_global_patterns(features)
            mistakes = self.get_global_mistakes()

            blocks = []

            if patterns:
                text = "\n".join(f"- {p}" for p in patterns[:8])
                blocks.append(f"""
GLOBAL SUCCESS PATTERNS (ACROSS PROJECTS):
{text}
""".strip())

            if mistakes:
                text = "\n".join(f"- {m}" for m in mistakes[:8])
                blocks.append(f"""
GLOBAL FAILURE PATTERNS (AVOID THESE):
{text}
""".strip())

            if not blocks:
                return ""

            combined = "\n\n".join(blocks)

            log_info("[CPI] Global context built")

            return combined.strip()

        except Exception as e:
            log_error(f"[CPI] Context build failed → {e}")
            return ""

    # -----------------------------
    # INTELLIGENCE SIGNALS
    # -----------------------------

    def get_intelligence_signals(self, features=None):
        """
        Lightweight signals for decision engines
        """
        try:
            patterns = self.get_global_patterns(features, limit=5)
            mistakes = self.get_global_mistakes(limit=5)

            signals = {
                "pattern_count": len(patterns),
                "mistake_count": len(mistakes),
                "has_strong_patterns": len(patterns) >= 3,
                "risk_detected": len(mistakes) >= 3
            }

            return signals

        except Exception as e:
            log_error(f"[CPI] Signal generation failed → {e}")
            return {
                "pattern_count": 0,
                "mistake_count": 0,
                "has_strong_patterns": False,
                "risk_detected": False
            }
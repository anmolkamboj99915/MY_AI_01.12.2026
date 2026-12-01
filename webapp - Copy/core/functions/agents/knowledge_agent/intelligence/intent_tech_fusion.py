from core.functions.logging.logger import log_info


class IntentTechFusion:
    """
    Stage 30 — Intent + Tech Fusion Layer

    Purpose:
    - combine:
        • query analyzer signals
        • tech classifier output
        • intent detector output
    - resolve ambiguity
    - assign confidence
    - decide execution strategy

    Output:
    {
        "techs": list[str],
        "intent": str,
        "confidence": float,
        "strategy": "direct | exploratory | deep"
    }

    Rules:
    - NO retrieval
    - deterministic
    """

    DEFAULT_INTENT = "build"

    def run(self, analysis, techs, intent):
        if not isinstance(analysis, dict):
            analysis = {}

        if not isinstance(techs, (list, tuple, set)):
            techs = []

        if not isinstance(intent, str):
            intent = self.DEFAULT_INTENT
        else:
            intent = intent.strip().lower()

        signals = analysis.get("signals", {})
        complexity = analysis.get("complexity", "low")
        is_code = bool(analysis.get("is_code_query", False))

        seen = set()
        deduped = []

        for t in techs:
            if not t:
                continue
            if t in seen:
                continue
            seen.add(t)
            deduped.append(t)

        techs = deduped

        # ---------------------------
        # 1. INTENT CORRECTION
        # ---------------------------
        intent = self._refine_intent(intent, signals, is_code)

        # ---------------------------
        # 2. TECH FILTERING
        # ---------------------------
        techs = self._filter_techs(techs, analysis)

        # ---------------------------
        # 3. CONFIDENCE SCORE
        # ---------------------------
        confidence = self._compute_confidence(
            techs=techs,
            intent=intent,
            signals=signals,
            complexity=complexity
        )

        # ---------------------------
        # 4. STRATEGY SELECTION
        # ---------------------------
        strategy = self._select_strategy(
            complexity=complexity,
            confidence=confidence,
            is_code=is_code,
            signals=signals
        )

        result = {
            "techs": techs,
            "intent": intent,
            "confidence": confidence,
            "strategy": strategy
        }

        try:
            log_info(f"[FUSION] intent={intent} techs={techs} strategy={strategy} conf={confidence}")
        except Exception:
            pass

        return result

    # --------------------------------------------------
    # INTENT REFINEMENT
    # --------------------------------------------------

    def _refine_intent(self, intent, signals, is_code):
        if signals.get("has_error_terms"):
            return "debug"

        if is_code and intent == "explain":
            return "build"

        return intent or self.DEFAULT_INTENT

    # --------------------------------------------------
    # TECH FILTERING
    # --------------------------------------------------

    def _filter_techs(self, techs, analysis):
        """
        Remove noise techs if query too generic
        """
        if not techs:
            return []

        tokens = analysis.get("tokens", [])

        # if very short query → avoid over-detection
        if len(tokens) <= 3:
            return techs[:1]

        return techs

    # --------------------------------------------------
    # CONFIDENCE
    # --------------------------------------------------

    def _compute_confidence(self, techs, intent, signals, complexity):
        score = 0.0

        if techs:
            score += 0.4

        if intent:
            score += 0.2

        if signals.get("has_error_terms"):
            score += 0.2

        if signals.get("has_code_keywords"):
            score += 0.1

        if complexity == "high":
            score -= 0.1

        return round(min(max(score, 0.0), 1.0), 3)

    # --------------------------------------------------
    # STRATEGY
    # --------------------------------------------------

    def _select_strategy(self, complexity, confidence, is_code, signals):
        """
        Strategy controls how deep pipeline should go
        """

        # HIGH CONFIDENCE → DIRECT
        if confidence > 0.7 and complexity == "low":
            return "direct"

        # CODE OR DEBUG → DEEP
        if is_code or signals.get("has_error_terms"):
            return "deep"

        # DEFAULT → EXPLORATORY
        return "exploratory"
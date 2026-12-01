from core.functions.logging.logger import log_info, log_error


class QualityScorer:
    """
    Stage-5 Code Quality Scorer

    Purpose:
    - Evaluate generated code quality
    - Provide score (0 → 100)
    - Generate signals for:
        - retry decisions
        - prompt evolution
        - learning system

    Designed to be:
    - Fast (no heavy parsing)
    - Safe (no execution)
    - Heuristic-based but effective
    """

    def __init__(self):
        pass

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_str(self, value):
        try:
            return str(value or "")
        except Exception:
            return ""

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    # ---------------------------
    # CORE SCORING
    # ---------------------------

    def score(self, code, feedback=None):
        """
        Main scoring function
        Returns:
            {
                "score": int,
                "breakdown": dict,
                "signals": dict
            }
        """
        try:
            code = self._safe_str(code)

            if not code:
                return self._empty_result()

            breakdown = {}

            # ---------------------------
            # BASIC STRUCTURE
            # ---------------------------
            breakdown["length"] = self._score_length(code)
            breakdown["structure"] = self._score_structure(code)
            breakdown["imports"] = self._score_imports(code)
            breakdown["syntax"] = self._score_syntax(code)

            # ---------------------------
            # QUALITY SIGNALS
            # ---------------------------
            breakdown["readability"] = self._score_readability(code)
            breakdown["modularity"] = self._score_modularity(code)

            # ---------------------------
            # FEEDBACK IMPACT
            # ---------------------------
            breakdown["feedback"] = self._score_feedback(feedback)

            # ---------------------------
            # FINAL SCORE
            # ---------------------------
            total = 0
            for v in breakdown.values():
                try:
                    total += float(v)
                except Exception:
                    continue

            # normalize to 100 scale
            max_possible = 90  # sum of all max component scores
            normalized = (total / max_possible) * 100 if max_possible else 0

            final_score = int(max(0, min(100, normalized)))

            signals = self._build_signals(final_score, breakdown)

            log_info(f"[QUALITY] Score → {final_score}")

            return {
                "score": final_score,
                "breakdown": breakdown,
                "signals": signals
            }

        except Exception as e:
            log_error(f"[QUALITY] Scoring failed → {e}")
            return self._empty_result()

    # ---------------------------
    # SCORING COMPONENTS
    # ---------------------------

    def _score_length(self, code):
        length = len(code)

        if length < 50:
            return 5
        elif length < 200:
            return 10
        elif length < 1000:
            return 15
        else:
            return 10  # too large penalty

    def _score_structure(self, code):
        score = 0

        if "def " in code:
            score += 10
        if "class " in code:
            score += 10
        if "if __name__" in code:
            score += 5

        return min(score, 20)

    def _score_imports(self, code):
        if "import " in code or "from " in code:
            return 10
        return 3

    def _score_syntax(self, code):
        try:
            compile(code, "<generated>", "exec")
            return 15
        except Exception:
            return 5

    def _score_readability(self, code):
        lines = code.split("\n")

        if not lines:
            return 0

        avg_len = sum(len(l) for l in lines) / len(lines)

        if avg_len < 120:
            return 10
        return 5

    def _score_modularity(self, code):
        functions = code.count("def ")
        classes = code.count("class ")

        if functions + classes >= 3:
            return 10
        elif functions + classes >= 1:
            return 5
        return 2

    def _score_feedback(self, feedback):
        feedback = feedback if isinstance(feedback, dict) else {}

        issues = self._safe_list(feedback.get("issues", []))
        improvements = self._safe_list(feedback.get("improvements", []))

        penalty = len(issues) * 2
        bonus = len(improvements)

        score = 10 - penalty + bonus

        return max(0, min(10, score))

    # ---------------------------
    # SIGNAL GENERATION
    # ---------------------------

    def _build_signals(self, score, breakdown):
        try:
            signals = {
                "needs_retry": False,
                "is_good": False,
                "is_excellent": False,
                "weak_areas": []
            }

            if score < 40:
                signals["needs_retry"] = True

            if score >= 70:
                signals["is_good"] = True

            if score >= 85:
                signals["is_excellent"] = True

            for key, value in breakdown.items():
                try:
                    value = float(value)
                except Exception:
                    continue

                # contextual weak detection
                if key == "syntax" and value <= 5:
                    signals["weak_areas"].append(key)
                elif key == "imports" and value < 5:
                    signals["weak_areas"].append(key)
                elif key not in ("syntax", "imports") and value <= 5:
                    signals["weak_areas"].append(key)

            return signals

        except Exception as e:
            log_error(f"[QUALITY] Signal build failed → {e}")
            return {}

    # ---------------------------
    # EMPTY RESULT
    # ---------------------------

    def _empty_result(self):
        return {
            "score": 0,
            "breakdown": {},
            "signals": {
                "needs_retry": True,
                "is_good": False,
                "is_excellent": False,
                "weak_areas": []
            }
        }
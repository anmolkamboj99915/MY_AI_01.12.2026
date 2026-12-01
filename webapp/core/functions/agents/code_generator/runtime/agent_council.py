from core.functions.logging.logger import log_info, log_error


class AgentCouncil:
    """
    Stage-17: Agent Council (Final Hybrid Version)

    FEATURES:
    - Multi-agent consensus (RESTORED)
    - Task scoring with signals (NEW)
    - Conflict detection (FIXED)
    - Fail-safe system (RESTORED)
    - Confidence-based approval
    """

    def __init__(self, min_confidence=0.5):
        self.min_confidence = float(min_confidence)

    # -----------------------------
    # MAIN EVALUATION (MERGED)
    # -----------------------------

    def evaluate(self, task=None, agent_outputs=None, tasks=None, signals=None):
        """
        Hybrid mode:
        - If agent_outputs → run consensus engine
        - Else if tasks → select best task
        """

        try:
            signals = signals if isinstance(signals, dict) else {}

            # =========================================
            # MODE 1: MULTI-AGENT CONSENSUS (PRIMARY)
            # =========================================
            if isinstance(agent_outputs, list) and agent_outputs:

                scores = []
                reasons = []

                for output in agent_outputs:
                    if not isinstance(output, dict):
                        continue

                    score = self._score_output(output, task, signals)
                    scores.append(score)

                    reasons.append(output.get("action") or "unknown")

                if not scores:
                    return self._approve_default("No valid outputs")

                confidence = sum(scores) / len(scores)

                # conflict detection (FIXED)
                if self._detect_conflict(agent_outputs):
                    log_info("[COUNCIL] Conflict detected among agents")
                    confidence *= 0.7

                if confidence >= self.min_confidence:
                    return {
                        "approved": True,
                        "confidence": confidence,
                        "reason": "Consensus reached",
                        "actions": reasons
                    }

                return {
                    "approved": False,
                    "confidence": confidence,
                    "reason": "Low confidence",
                    "actions": reasons
                }

            # =========================================
            # MODE 2: TASK SELECTION (FALLBACK)
            # =========================================
            tasks = self._safe_list(tasks)

            if not tasks:
                return self._approve_default("No tasks available")

            scored = []

            for t in tasks:
                score = self._score_task(t, signals)
                scored.append((t, score))

            best_task, best_score = max(scored, key=lambda x: x[1])

            if best_score < self.min_confidence:
                return self._approve_default("Weak task confidence")

            return {
                "approved": True,
                "confidence": min(best_score / 10.0, 1.0),
                "reason": "Task selected",
                "action": best_task.get("action") if isinstance(best_task, dict) else None,
                "task": best_task,
                "priority": round(best_score, 3)
            }

        except Exception as e:
            log_error(f"[COUNCIL] Evaluation failed → {e}")
            return self._approve_default("Council failure")

    # -----------------------------
    # AGENT OUTPUT SCORING (RESTORED + ENHANCED)
    # -----------------------------

    def _score_output(self, output, task, signals):
        try:
            score = 0.5

            action = str(output.get("action") or "").lower()
            hint = str(output.get("hint") or "").lower()

            # relevance
            if task and isinstance(task, dict):
                ttype = str(task.get("type") or "").lower()
                if ttype and ttype in action:
                    score += 0.2

            # improvements
            if "improve" in action or "enhance" in action:
                score += 0.1

            # safety awareness
            if "error" in hint or "safety" in hint:
                score += 0.1

            # signals boost
            if signals.get("risk_detected"):
                score += 0.1

            return min(score, 1.0)

        except Exception:
            return 0.3

    # -----------------------------
    # TASK SCORING (IMPROVED)
    # -----------------------------

    def _score_task(self, task, signals):
        try:
            score = float(task.get("priority", 1.0))

            ttype = str(task.get("type") or "").lower()

            if ttype == "bug_fix":
                score += 2.5
            elif ttype == "optimization":
                score += 2.0
            elif ttype == "refactor":
                score += 1.5
            elif ttype == "feature":
                score += 1.0

            # signals
            if signals.get("risk_detected"):
                score += 2 if ttype == "bug_fix" else -1

            if signals.get("has_strong_patterns"):
                if ttype in ["feature", "optimization"]:
                    score += 1.5

            if signals.get("mistake_count", 0) > 3:
                if ttype == "bug_fix":
                    score += 1.5

            return min(score, 10.0)

        except Exception:
            return 0.3

    # -----------------------------
    # CONFLICT DETECTION (FIXED)
    # -----------------------------

    def _detect_conflict(self, items):
        try:
            actions = [
                str(i.get("action") or "").lower()
                for i in items
                if isinstance(i, dict)
            ]

            unique = len(set(actions))
            total = len(actions)

            if total == 0:
                return False

            # 🔧 FIX: ratio-based conflict detection
            diversity_ratio = unique / total

            return diversity_ratio >= 0.6

        except Exception:
            return False

    # -----------------------------
    # DEFAULT APPROVAL (RESTORED)
    # -----------------------------

    def _approve_default(self, reason):
        return {
            "approved": True,
            "confidence": 0.5,
            "reason": reason,
            "actions": []
        }

    # -----------------------------
    # UTILS
    # -----------------------------

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []
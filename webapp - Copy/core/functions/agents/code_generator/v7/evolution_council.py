from core.functions.logging.logger import log_info, log_error


class EvolutionCouncil:
    """
    Stage-13: Evolution Council (Consensus Engine)

    PURPOSE:
    - Validate mutation plans using multi-agent reasoning
    - Prevent unsafe evolution
    - Ensure only high-confidence changes are applied

    MEMBERS:
    - Planner (structure validity)
    - Debugger (risk detection)
    - Generator (feasibility)
    - Learning (pattern support)
    """

    def __init__(self):
        self.members = [
            self._planner_vote,
            self._debugger_vote,
            self._generator_vote,
            self._learning_vote
        ]

    # -----------------------------
    # MAIN DECISION
    # -----------------------------

    def evaluate(self, plan):
        """
        Evaluate mutation plan with consensus voting
        """
        try:
            if not isinstance(plan, list):
                return self._reject("Invalid plan format")

            votes = []

            for member in self.members:
                try:
                    vote = member(plan)
                    if isinstance(vote, dict):
                        votes.append(vote)
                except Exception as e:
                    log_error(f"[COUNCIL] Member failed → {e}")

            return self._aggregate_votes(votes)

        except Exception as e:
            log_error(f"[COUNCIL] Evaluation failed → {e}")
            return self._reject("Council failure")

    # -----------------------------
    # MEMBERS
    # -----------------------------

    def _planner_vote(self, plan):
        """
        Checks structure-level validity
        """
        try:
            for step in plan:
                if "action" not in step:
                    return self._vote(False, "Invalid structure")

            return self._vote(True, "Structure valid")

        except Exception:
            return self._vote(False, "Planner error")

    def _debugger_vote(self, plan):
        """
        Checks risk level
        """
        try:
            for step in plan:
                action = step.get("action", "")

                if action in ("delete_file", "overwrite_core"):
                    return self._vote(False, "High-risk action")

            return self._vote(True, "No critical risk")

        except Exception:
            return self._vote(False, "Debugger error")

    def _generator_vote(self, plan):
        """
        Checks feasibility
        """
        try:
            for step in plan:
                if step.get("action") == "split_file":
                    if not step.get("file"):
                        return self._vote(False, "Missing file for split")

            return self._vote(True, "Feasible")

        except Exception:
            return self._vote(False, "Generator error")

    def _learning_vote(self, plan):
        """
        Checks pattern support (light heuristic)
        """
        try:
            if not plan:
                return self._vote(False, "Empty plan")

            # simple heuristic: allow small plans
            if len(plan) > 5:
                return self._vote(False, "Too many changes")

            return self._vote(True, "Pattern acceptable")

        except Exception:
            return self._vote(False, "Learning error")

    # -----------------------------
    # VOTING SYSTEM
    # -----------------------------

    def _vote(self, approved, reason):
        return {
            "approved": bool(approved),
            "reason": str(reason)
        }

    def _aggregate_votes(self, votes):
        try:
            if not votes:
                return self._reject("No votes")

            approvals = sum(1 for v in votes if v["approved"])
            total = len(votes)

            # majority rule
            if approvals >= (total // 2 + 1):
                log_info(f"[COUNCIL] Approved ({approvals}/{total})")
                return {
                    "approved": True,
                    "confidence": approvals / total,
                    "reasons": [v["reason"] for v in votes]
                }

            log_info(f"[COUNCIL] Rejected ({approvals}/{total})")
            return self._reject("Consensus not reached", votes)

        except Exception as e:
            log_error(f"[COUNCIL] Aggregation failed → {e}")
            return self._reject("Aggregation failure")

    def _reject(self, reason, votes=None):
        reason_str = str(reason)

        return {
            "approved": False,
            "confidence": 0.0,
            "reason": reason_str,          # backward compatibility
            "reasons": [reason_str],       # structured format
            "votes": votes or []
        }
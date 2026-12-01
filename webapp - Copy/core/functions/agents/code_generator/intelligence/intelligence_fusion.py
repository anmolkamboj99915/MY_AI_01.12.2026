from core.functions.logging.logger import log_info, log_error

# Optional intelligence modules (fail-safe)
try:
    from .cross_project_intelligence import CrossProjectIntelligence
except Exception:
    CrossProjectIntelligence = None

try:
    from .feature_solution_mapper import FeatureSolutionMapper
except Exception:
    FeatureSolutionMapper = None

try:
    from .github_live_learning import GitHubLiveLearning
except Exception:
    GitHubLiveLearning = None


class IntelligenceFusion:
    """
    INTELLIGENCE FUSION ENGINE

    PURPOSE:
    - Combine all intelligence sources
    - Produce unified signals for decision making

    DESIGN:
    - Lightweight
    - Fail-safe
    - Fast
    """

    def __init__(self):
        try:
            self.cpi = CrossProjectIntelligence() if CrossProjectIntelligence else None
        except Exception as e:
            log_error(f"[FUSION] CPI init failed → {e}")
            self.cpi = None

        try:
            self.fsm = FeatureSolutionMapper() if FeatureSolutionMapper else None
        except Exception as e:
            log_error(f"[FUSION] FSM init failed → {e}")
            self.fsm = None

        try:
            self.github = GitHubLiveLearning() if GitHubLiveLearning else None
        except Exception as e:
            log_error(f"[FUSION] GitHub learning init failed → {e}")
            self.github = None

    # =========================
    # MAIN ENTRY
    # =========================

    def collect(self, features=None, project_type=None):
        """
        Collect and fuse signals
        """
        # ✅ FIX: normalize features
        features = [
            str(f).lower().strip()
            for f in (features if isinstance(features, list) else [])
            if isinstance(f, str) and f.strip()
        ]
        try:
            signals = {
                "pattern_count": 0,
                "mistake_count": 0,
                "has_strong_patterns": False,
                "risk_detected": False
            }

            # ---- CPI SIGNALS ----
            signals = self._merge(signals, self._from_cpi(features))

            # ---- FSM SIGNALS ----
            signals = self._merge(signals, self._from_fsm(features))

            # ---- GITHUB SIGNALS ----
            signals = self._merge(signals, self._from_github(features, project_type))

            log_info(f"[FUSION] Signals → {signals}")

            return signals

        except Exception as e:
            log_error(f"[FUSION] Collection failed → {e}")
            return {
                "pattern_count": 0,
                "mistake_count": 0,
                "has_strong_patterns": False,
                "risk_detected": False
            }

    # =========================
    # SOURCE HANDLERS
    # =========================

    def _from_cpi(self, features):
        try:
            if not self.cpi:
                return {}

            return self.cpi.get_intelligence_signals(features)

        except Exception as e:
            log_error(f"[FUSION] CPI failed → {e}")
            return {}

    def _from_fsm(self, features):
        try:
            if not self.fsm:
                return {}

            return self.fsm.get_solution_signals(features)

        except Exception as e:
            log_error(f"[FUSION] FSM failed → {e}")
            return {}

    def _from_github(self, features, project_type):
        try:
            if not self.github:
                return {}

            patterns = self.github.fetch(features, project_type)

            count = len(patterns) if isinstance(patterns, list) else 0

            return {
                "pattern_count": count,
                "has_strong_patterns": count >= 3
            }

        except Exception as e:
            log_error(f"[FUSION] GitHub failed → {e}")
            return {}

    # =========================
    # MERGER
    # =========================

    def _merge(self, base, new):
        try:
            if not isinstance(new, dict):
                return base

            # pattern_count → max
            if "pattern_count" in new:
                value = new.get("pattern_count")
                if isinstance(value, (int, float)):
                    value = int(value)
                    if value >= 0:
                        base["pattern_count"] = max(
                            base.get("pattern_count", 0),
                            value
                        )

            # mistake_count → max
            if "mistake_count" in new:
                value = new.get("mistake_count")
                if isinstance(value, (int, float)):
                    value = int(value)
                    if value >= 0:
                        base["mistake_count"] = max(
                            base.get("mistake_count", 0),
                            value
                        )

            # has_strong_patterns → OR
            if "has_strong_patterns" in new:
                base["has_strong_patterns"] = (
                    base.get("has_strong_patterns") or
                    bool(new.get("has_strong_patterns"))
                )

            # risk_detected → OR
            if "risk_detected" in new:
                base["risk_detected"] = (
                    base.get("risk_detected") or
                    bool(new.get("risk_detected"))
                )

            # ✅ FIX: integrate FSM signals
            if "strong_match" in new:
                base["has_strong_patterns"] = (
                    base.get("has_strong_patterns") or
                    bool(new.get("strong_match"))
                )
            
            # ✅ FIX: use solution density to boost pattern strength
            if "solution_density" in new:
                value = new.get("solution_density")
                if isinstance(value, (int, float)):
                    value = int(value)
                    if value >= 2:
                        base["has_strong_patterns"] = True
                        
            base.setdefault("pattern_count", 0)
            base.setdefault("mistake_count", 0)
            base.setdefault("has_strong_patterns", False)
            base.setdefault("risk_detected", False)
            base["has_strong_patterns"] = bool(base.get("has_strong_patterns"))
            base["risk_detected"] = bool(base.get("risk_detected"))
            
            return base

        except Exception as e:
            log_error(f"[FUSION] Merge failed → {e}")
            return base
        
    
    def build_intelligence_context(self, features=None, project_type=None):
        """
        Build FULL intelligence block for prompt injection
        """
        features = [
            str(f).lower().strip()
            for f in (features if isinstance(features, list) else [])
            if isinstance(f, str) and f.strip()
        ]

        try:
            blocks = []

            # ---- CPI ----
            if self.cpi:
                ctx = self.cpi.build_global_context(features)
                if ctx:
                    blocks.append(ctx)

            # ---- FSM ----
            if self.fsm:
                ctx = self.fsm.build_solution_context(features)
                if ctx:
                    blocks.append(ctx)

            # ---- GITHUB ----
            if self.github:
                ctx = self.github.inject(features, project_type)
                if ctx:
                    blocks.append(ctx)

            if not blocks:
                return ""

            combined = "\n\n".join(blocks)

            log_info("[FUSION] Intelligence context built")

            return combined

        except Exception as e:
            log_error(f"[FUSION] Context build failed → {e}")
            return ""
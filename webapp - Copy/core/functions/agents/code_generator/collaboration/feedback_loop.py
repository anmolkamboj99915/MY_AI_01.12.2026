from core.functions.logging.logger import log_info, log_error

try:
    from ..intelligence.cross_project_intelligence import CrossProjectIntelligence
except Exception:
    CrossProjectIntelligence = None
try:
    from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import (
        store_mistake,
        store_pattern
    )
except Exception:
    def store_mistake(*args, **kwargs):
        pass

    def store_pattern(*args, **kwargs):
        pass


class FeedbackLoop:
    """
    Connects CodeGenerator with Debugger + Reviewer + Memory
    """

    def __init__(self, debugger_bridge=None, reviewer_bridge=None, bus=None):
        self.debugger = debugger_bridge
        self.reviewer = reviewer_bridge
        self.bus = bus

        try:
            self.cpi = CrossProjectIntelligence() if CrossProjectIntelligence else None
        except Exception:
            self.cpi = None

    def process(
        self,
        file_path,
        code,
        context=None,
        project_name=None,
        features=None
    ):
        if isinstance(features, (list, tuple, set)):
            features = list({
                str(f).strip().lower()
                for f in features
                if isinstance(f, str) and f.strip()
            })
        else:
            features = []

        result = {
            "success": True,
            "issues": [],
            "fixes": [],
            "improvements": [],
            "suggestions": [],
            "retry_required": False,
            "retry_hint": "",
            "reviewer_fallback": False,
            "debugger_fallback": False
        }

        # ---------------- DEBUGGER ----------------
        debug_data = {}
        issues = []
        fixes = []
        try:
            if self.debugger and hasattr(self.debugger, "analyze"):
                debug_data = self.debugger.analyze(file_path, code, context)
                if isinstance(debug_data, dict):
                    if debug_data.get("fallback"):
                        issues = []
                        fixes = []
                    else:
                        issues = debug_data.get("issues", [])
                        fixes = debug_data.get("fixes", [])

                    if debug_data.get("fallback"):
                        log_info(f"[FEEDBACK_LOOP] Debugger fallback → {file_path}")
                        result["debugger_fallback"] = True

                if not isinstance(issues, list):
                    issues = []
                if not isinstance(fixes, list):
                    fixes = []

                if issues:
                    result["issues"] = issues[:10]

                if fixes:
                    result["fixes"] = fixes[:10]

                if (
                    isinstance(debug_data, dict)
                    and not debug_data.get("fallback")
                    and self.debugger
                    and callable(getattr(self.debugger, "extract_learning", None))
                ):
                    learning = self.debugger.extract_learning(debug_data, file_path)
                else:
                    learning = []
                if not isinstance(learning, list):
                    learning = []

                cleaned_learning = []

                for item in learning:
                    if isinstance(item, dict) and item.get("content"):
                        content = str(item.get("content")).strip()
                        ltype = str(item.get("type") or "").lower().strip()

                        if not content:
                            continue

                        clean_item = {
                            "type": ltype or "unknown",
                            "content": content,
                            "file": file_path,
                            "source": "debugger"
                        }

                        cleaned_learning.append(clean_item)

                        if ltype in ["issue", "error", "bug", "failure", "mistake"]:
                            store_mistake({
                                "type": "mistake",
                                "content": content,
                                "file": file_path,
                                "source": "debugger",
                                "project_name": project_name or "unknown"
                            })

                        elif ltype in ["fix", "pattern"]:
                            if len(content) > 10:
                                store_pattern({
                                "type": "pattern",
                                "content": content,
                                "file": file_path,
                                "source": "debugger",
                                "project_name": project_name or "unknown"
                            })
                    
                
                # ✅ broadcast AFTER learning is built
                if cleaned_learning:
                    try:
                        if self.bus and callable(getattr(self.bus, "broadcast_learning", None)):
                            self.bus.broadcast_learning(cleaned_learning, source_agent="code_generator")
                    except Exception:
                        pass

                if self.cpi and project_name and cleaned_learning:
                    try:
                        self.cpi.ingest_project_learning(project_name, cleaned_learning)
                    except Exception as e:
                        log_error(f"[FEEDBACK_LOOP] CPI ingest (debugger) failed → {e}")

                if (
                    callable(getattr(self.debugger, "has_critical_issues", None))
                    and isinstance(debug_data, dict)
                    and not debug_data.get("fallback")
                    and self.debugger.has_critical_issues(debug_data)
                ):
                    result["success"] = False
                    result["retry_required"] = True
                    log_info(f"[FEEDBACK_LOOP] Critical issues → {file_path}")
                # safety: debugger gave no signals (treat as risky)
                if (
                    isinstance(debug_data, dict)
                    and not debug_data.get("fallback")
                    and not issues
                    and not fixes
                ):
                    log_info(f"[FEEDBACK_LOOP] Debugger returned clean result → {file_path}")
                    
        except Exception as e:
            log_error(f"[FEEDBACK_LOOP] Debugger phase failed → {e}")

        # ---------------- REVIEWER ----------------
        review_data = {}
        improvements = []
        suggestions = []
        try:
            if self.reviewer and hasattr(self.reviewer, "review"):
                review_data = self.reviewer.review(file_path, code, context)

                if not isinstance(review_data, dict):
                    review_data = {
                        "improvements": [],
                        "suggestions": [],
                        "fallback": True,
                        "raw": None
                    }

                # ✅ detect fallback via content (same strategy as DebuggerBridge)
                meta = {}

                if isinstance(review_data, dict):
                    meta = review_data.get("meta", {})
                    if not isinstance(meta, dict):
                        meta = {}

                raw = review_data.get("raw") if isinstance(review_data, dict) else None
                if isinstance(raw, dict):
                    raw_meta = raw.get("meta", {})
                    if isinstance(raw_meta, dict):
                        meta.update(raw_meta)
                elif isinstance(raw, str) and "fallback" in raw.lower():
                    meta["fallback"] = True   # ✅ ADD THIS
                is_fallback = (
                    isinstance(review_data, dict)
                    and (
                        review_data.get("fallback") is True
                        or (isinstance(meta, dict) and meta.get("fallback") is True)
                        # or "fallback active" in str(raw).lower()
                    )
                )

                if isinstance(review_data, dict):
                    review_data["fallback"] = bool(is_fallback)
                else:
                    review_data = {
                        "improvements": [],
                        "suggestions": [],
                        "fallback": True,
                        "raw": None
                    }

                if is_fallback:
                    log_info(f"[FEEDBACK_LOOP] Reviewer fallback → {file_path}")
                    result["reviewer_fallback"] = True
                    improvements = []
                    suggestions = []

                    # if (
                    #     not result.get("issues")
                    #     and not result.get("fixes")
                    #     and not result.get("improvements")
                    #     and not result.get("suggestions")
                    # ):
                    #     result["retry_required"] = True
                        
                else:
                    improvements = review_data.get("improvements", [])
                    suggestions = review_data.get("suggestions", [])
                    
                if not isinstance(improvements, list):
                    improvements = []
                if not isinstance(suggestions, list):
                    suggestions = []

                if improvements:
                    result["improvements"] = improvements[:10]

                if suggestions:
                    result["suggestions"] = suggestions[:10]

                if (
                    not review_data.get("fallback")
                    and self.reviewer
                    and callable(getattr(self.reviewer, "extract_learning", None))
                ):
                    learning = self.reviewer.extract_learning(review_data, file_path)
                else:
                    learning = []
                if not isinstance(learning, list):
                    learning = []

                cleaned_learning = []

                for item in learning:
                    if isinstance(item, dict) and item.get("content"):
                        content = str(item.get("content")).strip()
                        if not content:
                            continue

                        clean_item = {
                            "type": "pattern",
                            "content": content,
                            "file": file_path,
                            "source": "reviewer"
                        }

                        cleaned_learning.append(clean_item)

                        if len(clean_item["content"]) > 10 and not project_name:
                            store_pattern({
                            "type": "pattern",
                            "content": content,
                            "file": file_path,
                            "source": "reviewer",
                            "project_name": project_name or "unknown"
                        })
                        
                # ✅ broadcast AFTER reviewer learning is built
                if cleaned_learning:
                    try:
                        if self.bus and callable(getattr(self.bus, "broadcast_learning", None)):
                            self.bus.broadcast_learning(cleaned_learning, source_agent="code_generator")
                    except Exception:
                        pass
                if self.cpi and project_name and cleaned_learning:
                    try:
                        self.cpi.ingest_project_learning(project_name, cleaned_learning)
                    except Exception as e:
                        log_error(f"[FEEDBACK_LOOP] CPI ingest (reviewer) failed → {e}")

                if (
                    project_name
                    and not review_data.get("fallback")
                    and (len(improvements) >= 1 or len(suggestions) >= 1)
                ):
                    safe_improvements = improvements if isinstance(improvements, list) else []
                    safe_suggestions = suggestions if isinstance(suggestions, list) else []

                    content = " | ".join(
                        str(x) for x in (safe_improvements[:3] + safe_suggestions[:3]) if x
                    ).strip()
                    if not content:
                        content = "code quality improvement"

                    pattern = {
                        "project_name": project_name,
                        "file": file_path,
                        "features": features,
                        "type": "pattern",
                        "content": content,
                        "improvements": improvements[:5],
                        "suggestions": suggestions[:5],
                        "fallback": False
                    }
                    if (
                        isinstance(pattern, dict)
                        and not pattern.get("fallback")
                        and (
                            (isinstance(pattern.get("improvements"), list) and len(pattern["improvements"]) >= 1)
                            or
                            (isinstance(pattern.get("suggestions"), list) and len(pattern["suggestions"]) >= 2)
                        )
                    ):
                        if callable(store_pattern):
                            store_pattern(pattern)
                if (
                    callable(getattr(self.reviewer, "has_major_improvements", None))
                    and isinstance(review_data, dict)
                    and not review_data.get("fallback")
                    and self.reviewer.has_major_improvements(review_data)
                ):
                    result["retry_required"] = True
                    result["success"] = False
                    log_info(f"[FEEDBACK_LOOP] Major improvements required → {file_path}")

        except Exception as e:
            log_error(f"[FEEDBACK_LOOP] Reviewer phase failed → {e}")

        # ---------------- CONFLICT RESOLUTION ----------------
        try:
            debugger_failed = bool(result.get("issues") or result.get("fixes"))
            reviewer_has_signal = bool(result.get("improvements") or result.get("suggestions"))

            debugger_fallback = bool(result.get("debugger_fallback"))
            reviewer_fallback = bool(result.get("reviewer_fallback"))

            # RULE 1: Debugger has real issues → always fail
            if debugger_failed and not debugger_fallback:
                result["retry_required"] = True
                result["success"] = False
                log_info(f"[CONFLICT] Debugger priority applied → {file_path}")

            # RULE 2: Debugger fallback, reviewer has signals → trust reviewer
            elif debugger_fallback and reviewer_has_signal and not reviewer_fallback:
                result["retry_required"] = True
                result["success"] = False
                log_info(f"[CONFLICT] Reviewer used (debugger fallback) → {file_path}")

            # RULE 3: Both fallback → already handled later (do nothing)

            # RULE 4: Debugger clean but reviewer suggests improvements
            elif (not debugger_failed) and reviewer_has_signal and not reviewer_fallback:
                result["retry_required"] = True
                # result["success"] = False
                log_info(f"[CONFLICT] Soft retry from reviewer → {file_path}")

        except Exception as e:
            log_error(f"[CONFLICT] Resolution failed → {e}")
    
    
        # ---------------- FINAL ----------------
        # if (
        #     result.get("debugger_fallback")
        #     and not result.get("reviewer_fallback")
        #     and (result.get("improvements") or result.get("suggestions"))
        # ):
        #     result["retry_required"] = True

        # no issues log
        if (
            not result["issues"]
            and not result["improvements"]
            and not result["suggestions"]
            and not result.get("retry_required")
        ):
            log_info(f"[FEEDBACK_LOOP] No issues detected → {file_path}")

        # ✅ FINAL SAFETY (MUST BE LAST LOGIC)
        if (
            (result.get("reviewer_fallback") and result.get("debugger_fallback"))
            and not result.get("issues")
            and not result.get("fixes")
            and not result.get("improvements")
            and not result.get("suggestions")
        ):
            log_info(f"[FEEDBACK_LOOP] Skipping retry (no real signals) → {file_path}")
            result["retry_required"] = False
            result["success"] = True

        # ✅ NOW enforce retry → failure
        if result.get("retry_required"):
            if (
                result.get("issues")
                or result.get("fixes")
                or (
                    result.get("improvements")
                    and not result.get("debugger_fallback")
                    and not result.get("reviewer_fallback")
                    and result.get("retry_required")
                    and result.get("issues")
                )
            ):
                result["success"] = False
        
        if (
            result.get("debugger_fallback")
            and result.get("reviewer_fallback")
        ):
            log_info(f"[FEEDBACK_LOOP] Both agents fallback → {file_path}")

        # logs
        if not result["success"]:
            log_error(f"[FEEDBACK_LOOP] Generation failed → {file_path}")
        else:
            log_info(f"[FEEDBACK_LOOP] Generation passed → {file_path}")
            
            
        # retry hint
        if self.should_retry(result):
            hint = self.build_retry_hint(result)
            if hint:
                result["retry_hint"] = hint
                
        return result

    def should_retry(self, feedback_result):
        try:
            if not isinstance(feedback_result, dict):
                return False

            return (
                feedback_result.get("retry_required") is True or
                feedback_result.get("success") is False
            )

        except Exception as e:
            log_error(f"[FEEDBACK_LOOP] Retry check failed → {e}")
            return False

    def build_retry_hint(self, feedback_result):
        try:
            if not isinstance(feedback_result, dict):
                return ""

            issues = feedback_result.get("issues", [])
            fixes = feedback_result.get("fixes", [])
            improvements = feedback_result.get("improvements", [])
            suggestions = feedback_result.get("suggestions", [])

            hint_lines = []

            for issue in issues[:3]:
                if isinstance(issue, str) and issue.strip():
                    hint_lines.append(f"- Issue: {issue.strip()}")

            for fix in fixes[:3]:
                if isinstance(fix, str) and fix.strip():
                    hint_lines.append(f"- Fix: {fix.strip()}")

            if feedback_result.get("retry_required") or feedback_result.get("success") is False:
                for item in improvements[:2]:
                    if isinstance(item, str) and item.strip():
                        hint_lines.append(f"- Improve: {item.strip()}")

                for item in suggestions[:2]:
                    if isinstance(item, str) and item.strip():
                        hint_lines.append(f"- Suggest: {item.strip()}")

            if not hint_lines:
                return ""

            hint = "\n".join(hint_lines)

            return f"""
IMPORTANT FIXES REQUIRED:
{hint}

- Ensure code is correct and fully working
- Avoid repeating previous mistakes
""".strip()

        except Exception as e:
            log_error(f"[FEEDBACK_LOOP] Retry hint build failed → {e}")
            return ""
        
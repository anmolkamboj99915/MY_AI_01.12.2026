from core.functions.logging.logger import log_info, log_error
import threading


class DebuggerBridge:
    """
    Bridge between CodeGenerator and DebuggerAgent
    """

    def __init__(self, agent_bus=None):
        self.agent_bus = agent_bus
        self._using_fallback = False

        if not self.agent_bus or not callable(getattr(self.agent_bus, "send", None)):
            log_info("[DEBUGGER_BRIDGE] Using fallback debugger (no valid AgentBus)")

            self._using_fallback = True

            class _FallbackBus:
                def send(self, agent_name, message, context=None):
                    return {
                        "issues": [],
                        "fixes": [],
                        "meta": {"fallback": True},
                        "fallback": True
                    }

            self.agent_bus = _FallbackBus()

    def _validate_code(self, code):
        return isinstance(code, str) and bool(code.strip())

    def _safe_send(self, message, context=None, timeout=8):
        
        if self.agent_bus is None:
            log_error("[DEBUGGER_BRIDGE] AgentBus not available")
            return {
                "issues": [],
                "fixes": [],
                "meta": {"fallback": True},
                "fallback": True
            }
                
        result_data = {"value": None}
        fallback_flag = {"value": False}
        done = threading.Event()
        
        def target():
            nonlocal result_data, fallback_flag
            try:
                try:
                    send_fn = self.agent_bus.send
                except Exception as e:
                    log_error(f"[DEBUGGER_BRIDGE] Invalid send method → {e}")
                    result_data["value"] = None
                    fallback_flag["value"] = True
                    return

                try:
                    res = send_fn("debugger_agent", message, context)
                except TypeError:
                    try:
                        res = send_fn("debugger_agent", message)
                    except TypeError:
                        try:
                            res = send_fn(message)
                        except Exception as e:
                            log_error(f"[DEBUGGER_BRIDGE] All send attempts failed → {e}")
                            result_data["value"] = None
                            fallback_flag["value"] = True
                            return

                if res is None:
                    result_data["value"] = None
                    fallback_flag["value"] = True

                elif isinstance(res, dict):
                    try:
                        issues = res.get("issues")
                        fixes = res.get("fixes")
                    except Exception:
                        issues, fixes = [], []

                    if not isinstance(issues, list):
                        issues = []
                    if not isinstance(fixes, list):
                        fixes = []

                    issues = [i for i in issues if isinstance(i, str)]
                    fixes = [f for f in fixes if isinstance(f, str)]

                    try:
                        raw_meta = res.get("meta")
                    except Exception:
                        raw_meta = {}

                    if isinstance(raw_meta, dict):
                        meta = raw_meta
                    elif callable(getattr(raw_meta, "get", None)):
                        try:
                            meta = dict(raw_meta)
                        except Exception:
                            meta = {}
                    else:
                        meta = {}

                    fallback_val = bool(fallback_flag["value"])

                    try:
                        res_fallback = res.get("fallback")
                    except Exception:
                        res_fallback = None

                    try:
                        meta_fallback = meta.get("fallback")
                    except Exception:
                        meta_fallback = None

                    if isinstance(res_fallback, bool):
                        fallback_val = fallback_val or res_fallback

                    if isinstance(meta_fallback, bool):
                        fallback_val = fallback_val or meta_fallback

                    fallback_flag["value"] = bool(fallback_val)

                    base = res if isinstance(res, dict) else {}

                    result_data["value"] = {
                        **base,
                        "issues": issues,
                        "fixes": fixes,
                        "meta": meta,
                        "fallback": fallback_val
                    }

                elif isinstance(res, str):
                    clean = res.strip()
                    if clean:
                        result_data["value"] = {
                            "issues": [clean],
                            "fixes": [],
                            "meta": {},
                            "fallback": False
                        }
                    else:
                        result_data["value"] = None
                        fallback_flag["value"] = True
                else:
                    log_error("[DEBUGGER_BRIDGE] Invalid response type from debugger")
                    result_data["value"] = None
                    fallback_flag["value"] = True

            except Exception as e:
                log_error(f"[DEBUGGER_BRIDGE] Send failed → {e}")
                result_data["value"] = None
                fallback_flag["value"] = True

            finally:
                done.set()

        t = threading.Thread(target=target, daemon=True)
        t.start()

        finished = done.wait(timeout)

        if not finished:
            log_error("[DEBUGGER_BRIDGE] Timeout waiting for debugger response")
            try:
                if t.is_alive():
                    t.join(0.1)
            except Exception:
                pass
            self._using_fallback = True
            return {
                "issues": [],
                "fixes": [],
                "meta": {"fallback": True},
                "fallback": True
            }

        data = result_data.get("value")
        is_fallback = bool(fallback_flag.get("value"))

        if isinstance(data, dict):
            try:
                raw_meta = data.get("meta")
            except Exception:
                raw_meta = {}
            meta = raw_meta if isinstance(raw_meta, dict) else {}

            try:
                data_fallback = data.get("fallback")
            except Exception:
                data_fallback = None

            try:
                meta_fallback = meta.get("fallback")
            except Exception:
                meta_fallback = None

            if data_fallback is True:
                is_fallback = True
            elif meta_fallback is True:
                is_fallback = True

        self._using_fallback = is_fallback

        if data is None:
            log_error("[DEBUGGER_BRIDGE] No data returned from debugger")
        elif is_fallback:
            log_info("[DEBUGGER_BRIDGE] Fallback debugger used")
        else:
            log_info("[DEBUGGER_BRIDGE] Message sent successfully")
            
        if data is None:
            return {
                "issues": [],
                "fixes": [],
                "meta": {"fallback": True},
                "fallback": True
            }
        return data
    

    def analyze(self, file_path, code, context=None):
        if not self._validate_code(code):
            log_error(f"[DEBUGGER_BRIDGE] Invalid code for {file_path}")
            return {
                "issues": ["Invalid or empty code"],
                "fixes": [],
                "raw": None,
                "meta": {"fallback": True},
                "fallback": True
            }

        message = f"""
Analyze this file for bugs and issues:

FILE: {file_path}

CODE:
{code}
""".strip()

        response = self._safe_send(message, context)

        # if response is None:
        #     log_error(f"[DEBUGGER_BRIDGE] No response → {file_path}")
        #     return {
        #         "issues": [],
        #         "fixes": [],
        #         "raw": None,
        #         "meta": {"fallback": True},
        #         "fallback": True
        #     }

        normalized = self._normalize_response(response)
        if isinstance(normalized, dict):
            normalized["source"] = "debugger_bridge"
            normalized["file"] = file_path

        if isinstance(normalized, dict) and normalized.get("fallback"):
            log_info(f"[DEBUGGER_BRIDGE] Using fallback analysis → {file_path}")

        return normalized

    def _normalize_response(self, response):
        try:
            if isinstance(response, dict):
                try:
                    raw_meta = response.get("meta")
                except Exception:
                    raw_meta = {}

                if isinstance(raw_meta, dict):
                    meta = raw_meta
                elif callable(getattr(raw_meta, "get", None)):
                    try:
                        meta = dict(raw_meta)
                    except Exception:
                        meta = {}
                else:
                    meta = {}

                try:
                    response_fallback = response.get("fallback")
                except Exception:
                    response_fallback = None

                try:
                    meta_fallback = meta.get("fallback")
                except Exception:
                    meta_fallback = None

                is_fallback = bool(response_fallback) or bool(meta_fallback)

                try:
                    issues = response.get("issues", [])
                except Exception:
                    issues = []

                try:
                    fixes = response.get("fixes", [])
                except Exception:
                    fixes = []

                if not isinstance(issues, list):
                    issues = []
                if not isinstance(fixes, list):
                    fixes = []

                issues = [i for i in issues if isinstance(i, str) and i.strip()]
                fixes = [f for f in fixes if isinstance(f, str) and f.strip()]

                return {
                    "issues": issues,
                    "fixes": fixes,
                    "raw": response,
                    "meta": meta,
                    "fallback": is_fallback
                }

            if isinstance(response, str) and response.strip():
                lines = [l.strip() for l in response.split("\n") if l.strip()]

                issues = []
                fixes = []

                fix_keywords = ["fix", "should", "suggest", "recommend", "consider", "improve"]

                for line in lines:
                    lower = line.lower()

                    if any(k in lower for k in ["error", "exception", "fail", "missing", "invalid", "undefined"]):
                        issues.append(line)
                    elif any(k in lower for k in fix_keywords):
                        fixes.append(line)
                    else:
                        issues.append(line)

                return {
                    "issues": issues[:10],
                    "fixes": fixes[:10],
                    "raw": response,
                    "meta": {},
                    "fallback": False
                }

            return {
                "issues": ["Unrecognized debugger response"],
                "fixes": [],
                "raw": response,
                "meta": {},
                "fallback": True
            }

        except Exception as e:
            log_error(f"[DEBUGGER_BRIDGE] Normalize failed → {e}")
            return {
                "issues": ["Unrecognized debugger response"],
                "fixes": [],
                "raw": response,
                "meta": {},
                "fallback": True
            }

    def has_critical_issues(self, analysis):
        try:
            if isinstance(analysis, dict) and analysis.get("fallback"):
                return False

            if not isinstance(analysis, dict):
                return False

            issues = analysis.get("issues", [])
            if not isinstance(issues, list):
                return False

            critical_keywords = [
                "error", "exception", "crash", "missing",
                "missing import", "syntax", "fail", "failed",
                "traceback", "undefined", "not found", "invalid", "timeout",
            ]

            for issue in issues:
                if not isinstance(issue, str):
                    continue
                if any(k in issue.lower() for k in critical_keywords):
                    return True

            return False

        except Exception as e:
            log_error(f"[DEBUGGER_BRIDGE] Critical check failed → {e}")
            return False

    def extract_learning(self, analysis, file_path=None):
        try:
            if isinstance(analysis, dict) and analysis.get("fallback"):
                return []

            if not isinstance(analysis, dict):
                return []

            issues = analysis.get("issues", [])
            fixes = analysis.get("fixes", [])

            if isinstance(issues, list):
                issues = list(dict.fromkeys([i for i in issues if isinstance(i, str)]))

            if isinstance(fixes, list):
                fixes = list(dict.fromkeys([f for f in fixes if isinstance(f, str)]))

            learning = []

            for issue in issues:
                if isinstance(issue, str) and issue.strip():
                    learning.append({
                        "type": "issue",
                        "content": issue.strip(),
                        "file": file_path or "unknown",
                        "source": "debugger"
                    })

            for fix in fixes:
                if isinstance(fix, str) and fix.strip():
                    learning.append({
                        "type": "fix",
                        "content": fix.strip(),
                        "file": file_path or "unknown",
                        "source": "debugger"
                    })

            seen = set()
            unique = []

            for item in learning:
                key = (item["type"], item["content"].lower())
                if key not in seen:
                    seen.add(key)
                    unique.append(item)

            return unique[:15]

        except Exception as e:
            log_error(f"[DEBUGGER_BRIDGE] Learning extraction failed → {e}")
            return []
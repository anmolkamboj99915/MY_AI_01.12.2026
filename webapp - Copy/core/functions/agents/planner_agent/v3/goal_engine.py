import re

from core.functions.logging.logger import log_info, log_error


class GoalEngine:
    """
    Minimal safe Goal Engine
    Prevents crashes and provides basic goal handling
    """

    def __init__(self):
        pass

    # ---------------------------
    # PROCESS GOAL
    # ---------------------------

    def process(self, goal):
        try:
            if not goal:
                return {}

            # ---------------------------
            # STRING INPUT
            # ---------------------------
            if isinstance(goal, str):
                goal_text = goal.strip()
                if not goal_text:
                    return {}

                # ---------------- MULTI-GOAL DETECTION ----------------
                split_pattern = r"(?:\bthen\b|,)"
                parts = [p.strip() for p in re.split(split_pattern, goal_text, flags=re.IGNORECASE) if p.strip()]

                # ---------------- SINGLE GOAL ----------------
                if len(parts) == 1:
                    return {
                        "goal": goal_text,
                        "title": goal_text
                    }

                # ---------------- MULTI GOAL ----------------
                clean_parts = [p for p in parts if isinstance(p, str) and p.strip()]

                goal_graph = []

                for idx, part in enumerate(clean_parts):
                    goal_graph.append({
                        "goal": part,
                        "title": part,
                        "depends_on": [idx - 1] if idx > 0 else []
                    })

                return {
                    "multi_goal": True,
                    "goals": goal_graph
                }

            # ---------------------------
            # DICT INPUT
            # ---------------------------
            if isinstance(goal, dict):

                # ---------------- MULTI GOAL DIRECT INPUT ----------------
                if goal.get("multi_goal") and isinstance(goal.get("goals"), list):
                    cleaned = []

                    for i, g in enumerate(goal["goals"]):
                        if not isinstance(g, dict):
                            continue

                        text = str(g.get("goal") or g.get("title") or "").strip()
                        if not text:
                            continue

                        cleaned.append({
                            "goal": text,
                            "title": text,
                            "depends_on": g.get("depends_on") if isinstance(g.get("depends_on"), list) else ([i-1] if i > 0 else [])
                        })

                    return {
                        "multi_goal": True,
                        "goals": cleaned
                    }

                goal_text = goal.get("goal") or goal.get("title")

                if isinstance(goal_text, str):
                    goal_text = goal_text.strip()

                if not goal_text:
                    return {}

                safe_goal = dict(goal)
                safe_goal["goal"] = goal_text
                safe_goal["title"] = goal_text

                return safe_goal

            # ---------------------------
            # FALLBACK
            # ---------------------------
            fallback = str(goal).strip()
            if not fallback:
                return {}

            return {
                "goal": fallback,
                "title": fallback
            }

        except Exception as e:
            log_error(f"[GOAL_ENGINE] Processing failed → {e}")
            return {}

    # ---------------------------
    # EXPAND GOAL
    # ---------------------------

    def expand(self, goal_data):
        try:
            if not isinstance(goal_data, dict):
                return []

            # MULTI GOAL SUPPORT
            if goal_data.get("multi_goal") and isinstance(goal_data.get("goals"), list):
                expanded = []
                index_map = {}

                # FIRST PASS: build steps + map
                for original_idx, g in enumerate(goal_data["goals"]):
                    if not isinstance(g, dict):
                        continue

                    text = str(g.get("goal") or g.get("title") or "").strip()
                    if not text:
                        continue

                    new_index = len(expanded)
                    index_map[original_idx] = new_index

                    expanded.append({
                        "step": new_index + 1,
                        "description": text,
                        "status": "pending",
                        "type": "core",
                        "depends_on": []  # fill later
                    })

                # SECOND PASS: fix dependencies
                for original_idx, g in enumerate(goal_data["goals"]):
                    if original_idx not in index_map:
                        continue

                    new_index = index_map[original_idx]

                    deps = g.get("depends_on", [])
                    if not isinstance(deps, list):
                        deps = []

                    valid_deps = []

                    for d in deps:
                        try:
                            d_int = int(d)
                        except Exception:
                            continue

                        if d_int in index_map:
                            mapped = index_map[d_int]
                            if mapped != new_index:
                                valid_deps.append(mapped)

                    seen = set()
                    clean_deps = []
                    for d in valid_deps:
                        if d not in seen:
                            seen.add(d)
                            clean_deps.append(d)

                    expanded[new_index]["depends_on"] = clean_deps

                if not expanded:
                    return [{
                        "step": 1,
                        "description": "core system design",
                        "status": "pending",
                        "type": "fallback"
                    }]

                return expanded

            # SINGLE GOAL
            goal_text = goal_data.get("goal") or goal_data.get("title") or ""

            if not isinstance(goal_text, str) or not goal_text.strip():
                return [{
                    "step": 1,
                    "description": "core system design",
                    "status": "pending",
                    "type": "fallback"
                }]

            goal_text = goal_text.strip()

            # ✅ FIX: keep compatibility + improved structure
            steps = [
                {
                    "step": 1,
                    "description": goal_text,
                    "status": "pending",
                    "type": "core"  # preserved for compatibility
                },
                {
                    "step": 2,
                    "description": f"Understand goal: {goal_text}",
                    "status": "pending",
                    "type": "analysis"
                },
                {
                    "step": 3,
                    "description": f"Plan implementation: {goal_text}",
                    "status": "pending",
                    "type": "planning"
                }
            ]

            log_info(f"[GOAL_ENGINE] Expanded goal → {goal_text}")

            return steps

        except Exception as e:
            log_error(f"[GOAL_ENGINE] Expansion failed → {e}")
            return []
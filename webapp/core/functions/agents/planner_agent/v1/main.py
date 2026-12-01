import re
import copy
import json
from core.functions.logging.logger import log_info, log_error
from .prompt_builder import build_prompt
from .json_handler import extract_and_clean_json
from .validator import validate_structure
from .framework_rules import enforce_framework_rules
from .utils import normalize_files
from ..v2.project_detector import detect_project_type
from ..v2.pattern_loader import load_pattern
from ..v2.plan_merger import merge_pattern
from ..v2.plan_scorer import score_plan_advanced
from core.functions.memory.planner_agent_memory.planner_memory.feature_extractor import extract_features
from core.functions.memory.planner_agent_memory.planner_memory.project_registry import save_project, load_registry
from core.functions.memory.planner_agent_memory.planner_memory.similarity_engine import find_similar_projects
from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import (
    get_top_mistakes,
    store_mistake,
    get_top_patterns,
    store_pattern
)
from core.functions.memory.project_memory.project_memory import ProjectMemory
from core.functions.memory.planner_agent_memory.planner_intelligence.github_intelligence import get_trending_features
from core.functions.memory.planner_agent_memory.planner_strategy.strategy_engine import generate_strategy
class PlannerAgent:

    def __init__(self, llm):
        self.llm = llm

    def create_plan(self, user_prompt):

        if not isinstance(user_prompt, str):
            user_prompt = str(user_prompt or "")

        user_prompt = user_prompt.strip()[:2000]


        # 🔥 ADD memory context injection
        previous_context = ""

        try:
            temp_memory = ProjectMemory("__planner_global__")
            previous_context = temp_memory.get_context()
        except Exception:
            previous_context = ""

        base_prompt = build_prompt(
            user_prompt + ("\n\nMEMORY:\n" + previous_context[:2000] if previous_context else "")
        )

        try:
            mistakes = get_top_mistakes(limit=5)

            formatted = "\n".join(
                f"- ({m.get('count',1)}x) {str(m.get('error',''))[:200]}"
                for m in mistakes
                if isinstance(m, dict) and m.get("error")
            )

            prompt = f"""AVOID THESE PAST FAILURES:
{formatted}

{base_prompt}
""" if formatted else base_prompt

        except Exception:
            prompt = base_prompt

        max_attempts = 3
        parsed = None

        # ---------------- LLM GENERATION ----------------
        for attempt in range(max_attempts):

            try:
                response = self.llm.generate(prompt) or ""
            except Exception as e:
                log_error(f"Planner LLM call failed → {e}")
                if attempt == max_attempts - 1:
                    raise
                continue

            if not isinstance(response, str) or not response.strip():
                log_error("Empty planner response")
                if attempt == max_attempts - 1:
                    raise ValueError("Planner returned empty response")
                continue

            log_info(f"Planner attempt {attempt+1} response received")

            try:
                clean_json = extract_and_clean_json(response)
                if not isinstance(clean_json, dict):
                    raise ValueError("Invalid response type")

                parsed = clean_json

                if not isinstance(parsed, dict):
                    raise ValueError("Parsed plan is not a dict")

                log_info("Planner JSON parsed successfully")
                break

            except Exception as e:
                log_error(f"Planner parsing failed (attempt {attempt+1}) → {e}")

                if attempt == max_attempts - 1:
                    raise

                safe_response = (
                    str(response)
                    .replace("\\", "\\\\")
                    .replace('"', '\\"')
                )

                prompt = f"""The previous output was INVALID JSON.

ERROR:
{str(e)}

Fix the JSON.

STRICT RULES:
- Return ONLY valid JSON
- No explanation
- No extra text

PREVIOUS OUTPUT:
{safe_response}
"""

        if not isinstance(parsed, dict):
            raise ValueError("Planner failed to produce valid JSON")

        # ---------------- STAGE 1 ----------------
        project_type = detect_project_type(user_prompt)
        pattern = load_pattern(project_type)
        parsed = merge_pattern(parsed, pattern)

        parsed["files"] = [
            f for f in parsed.get("files", [])
            if isinstance(f, (str, dict))
        ]
        
        parsed["folders"] = [
            f for f in parsed.get("folders", [])
            if isinstance(f, str) and f.strip()
        ]

        # ---------------- SCORING + REFINEMENT ----------------
        score = score_plan_advanced(parsed)

        refinement_attempts = 0
        max_refinements = 2

        target_score = 40  # dynamic threshold baseline
        while refinement_attempts < max_refinements and score < target_score:

            log_info(f"[REFINEMENT LOOP] iteration={refinement_attempts+1}, score={score}")
            log_info(f"Low plan score: {score}, refining attempt {refinement_attempts + 1}")

            try:
                top_patterns = get_top_patterns(limit=3)

                pattern_context = "\n".join(
                    f"- {p.get('project_name')}: {p.get('features')}"
                    for p in top_patterns if isinstance(p, dict)
                )

            except Exception:
                pattern_context = ""

            try:
                safe_json = json.dumps(parsed)[:2000]
            except Exception:
                safe_json = json.dumps(parsed, default=lambda x: None)

            refined_prompt = f"""Improve this plan.

CURRENT PLAN:
{safe_json[:4000]}

ISSUE:
Score too low: {score}

USER REQUEST:
{user_prompt}

BEST KNOWN PATTERNS:
{pattern_context}

Focus on:
- better structure
- completeness
- production readiness

Return STRICT JSON ONLY.
"""     

            refined_prompt += f"""
                REFINEMENT ITERATION: {refinement_attempts + 1}

                IMPORTANT:
                - You MUST modify the plan structure
                - You MUST NOT return the same plan
                """

            try:
                response = self.llm.generate(refined_prompt) or ""
                clean_json = extract_and_clean_json(response)
                if not isinstance(clean_json, dict):
                    raise ValueError("Invalid response type")

                new_parsed = clean_json

                if not isinstance(new_parsed, dict):
                    raise ValueError("Refined output not dict")

                updated = merge_pattern(new_parsed, pattern)

                # 🔥 preserve refined values
                for k, v in new_parsed.items():
                    if isinstance(v, dict) and isinstance(updated.get(k), dict):
                        updated[k].update(v)
                    else:
                        updated[k] = v

                # compute new score FIRST
                new_score = score_plan_advanced(updated)

                if new_score > score:
                    parsed = updated
                    score = new_score
                else:
                    log_info(f"No improvement detected → continuing (score: {new_score})")

                refinement_attempts += 1

            except Exception as e:
                log_error(f"Refinement failed → {e}")

                try:
                    store_mistake({
                        "error": f"refinement_failed: {str(e)}",
                        "input": user_prompt,
                        "source": "planner_refinement"
                    })
                except Exception:
                    pass

                break
        
        # ✅ ACCEPT LOW SCORE PLAN IF NO IMPROVEMENT
        if score < target_score:
            log_info(f"Accepting low score plan: {score}")
        # ---------------- VALIDATION ----------------
        try:
            parsed = validate_structure(parsed)
        except Exception as e:
            log_error(f"Validation failed → {e}")

            try:
                store_mistake({"error": str(e), "input": user_prompt})
            except Exception:
                pass

            raise

        parsed = enforce_framework_rules(parsed, user_prompt)

        # preserve full file objects
        raw_files = parsed.get("files", [])

        normalized_paths = [
            f.get("path") if isinstance(f, dict) else f
            for f in normalize_files(raw_files)
            if (
                isinstance(f, str)
                or (isinstance(f, dict) and isinstance(f.get("path"), str) and f.get("path").strip())
            )
        ]

        existing_map = {}
        for f in raw_files:
            if isinstance(f, dict):
                path_value = f.get("path")
                if not isinstance(path_value, str):
                    continue

                key = re.sub(r"/+", "/", path_value.strip().replace("\\", "/")).lower()
                if key:
                    if key not in existing_map:
                        existing_map[key] = copy.deepcopy(f)
                    else:
                        existing = existing_map[key]

                        # prefer object with more data
                        if isinstance(f, dict) and isinstance(existing, dict):
                            if len(f.keys()) > len(existing.keys()):
                                existing_map[key] = copy.deepcopy(f)
            elif isinstance(f, str):
                key = re.sub(r"/+", "/", f.replace("\\", "/").strip()).lower()
                if key:
                    if key not in existing_map:
                        existing_map[key] = {"path": f}

        path_priority = {}

        for p in normalized_paths:
            if not isinstance(p, str):
                continue

            p = p.strip()
            if not p:
                continue

            key = p
            normalized_key = re.sub(r"/+", "/", key.strip().replace("\\", "/"))

            if normalized_key.startswith("./"):
                normalized_key = normalized_key[2:]

            if normalized_key.endswith("/") and len(normalized_key) > 1:
                normalized_key = normalized_key[:-1]

            lookup_key = normalized_key.lower()
            depth = normalized_key.count("/")


            if lookup_key not in path_priority or depth > path_priority[lookup_key][0]:
                path_priority[lookup_key] = (depth, key)

        new_files = []

        seen = set()

        for _, p in sorted(
            path_priority.values(),
            key=lambda x: (x[0], x[1].replace("\\", "/"))
        ):
            lookup_key = p.replace("\\", "/").strip().lower()
            if lookup_key in seen:
                continue
            seen.add(lookup_key)

            if lookup_key in existing_map:
                f = copy.deepcopy(existing_map[lookup_key]) # clone
                f["path"] = p
                new_files.append(f)
            else:
                new_files.append({
                    "path": p,
                })

        clean_files = []
        for f in new_files:
            if isinstance(f, dict):
                path = f.get("path")
                if isinstance(path, str) and path.strip():
                    clean_files.append(f)

        parsed["files"] = clean_files if clean_files else [{"path": "main.py", "content": ""}]

        # ---------------- STAGE 2 ----------------
        try:
            features = extract_features(parsed)
            registry = load_registry()
            similar_projects = find_similar_projects(registry, features)
            similar_projects = [
                p for p in similar_projects
                if isinstance(p, dict) and p.get("project_name") != parsed.get("project_name")
            ]

        except Exception as e:
            log_error(f"Feature/similarity failed → {e}")
            features = []
            similar_projects = []

        # ---------------- STAGE 4 ----------------
        try:
            trends = get_trending_features()
            trend_features = trends.get(project_type, []) if isinstance(trends, dict) else []

        except Exception as e:
            log_error(f"Trend fetch failed → {e}")
            trend_features = []

        # ---------------- STAGE 5 ----------------
        try:
            store_pattern({
                "project_name": parsed.get("project_name"),
                "features": features,
                "type": project_type
            })

        except Exception as e:
            log_error(f"Pattern store failed → {e}")

        # ---------------- SAVE ----------------
        try:
            save_project({
                "project_name": parsed.get("project_name"),
                "features": features,
                "type": project_type
            })
        except Exception as e:
            log_error(f"Planner memory save failed → {e}")

        # ---------------- STRATEGY ----------------
        try:
            strategy = generate_strategy(parsed)
        except Exception as e:
            log_error(f"Strategy generation failed → {e}")
            strategy = {}

        # ---------------- TREND APPLICATION ----------------
        if trend_features:
            if not isinstance(parsed.get("enhancements"), list):
                parsed["enhancements"] = []

            for t in trend_features:
                if isinstance(t, str) and t not in parsed["enhancements"]:
                    parsed["enhancements"].append(t)

        # ---------------- FINAL OUTPUT ----------------
        parsed["metadata"] = {
            "features": features,
            "similar_projects": similar_projects,
            "trending_features": trend_features,
            "strategy": strategy,
            "type": project_type
        }
        
        parsed["strategy"] = strategy if isinstance(strategy, dict) else {}
        # ✅ ENSURE REQUIRED OUTPUT KEYS EXIST
        parsed.setdefault("task_graph", [])
        parsed.setdefault("execution_plan", [])
        # parsed.setdefault("strategy", parsed.get("metadata", {}).get("strategy", {}))
        parsed.setdefault("risk", {})
        parsed.setdefault("explanation", "Auto-generated plan")
        
        # ---------------- PLAN STORE ----------------
        memory = None

        try:
            project_name = parsed.get("project_name")

            if isinstance(project_name, str) and project_name.strip():
                memory = ProjectMemory(project_name)
                memory.add_plan({
                    "project_name": project_name,
                    "folders": parsed.get("folders", []),
                    "files": parsed.get("files", []),
                    "features": features if isinstance(features, list) else [],
                    "type": project_type,
                    "enhancements": parsed.get("enhancements", []),
                    "metadata": parsed.get("metadata", {})
                })

        except Exception as e:
            log_error(f"Planner → memory store failed → {e}")


        # ---------------- FAILURE LEARNING (ALWAYS RUN) ----------------
        try:
            last_build = None
            if memory and hasattr(memory, "get_last_build_result"):
                try:
                    last_build = memory.get_last_build_result()
                except Exception:
                    last_build = None

            if isinstance(last_build, dict):
                failures = last_build.get("failed", [])
                failure_reasons = last_build.get("failure_reasons", {})

                for f in failures[:5]:
                    reason = failure_reasons.get(f, "unknown")

                    store_mistake({
                        "error": f"build_failed_file: {f} | reason: {reason}",
                        "input": user_prompt,
                        "source": "builder_feedback"
                    })

        except Exception:
            pass
        

        return parsed
    
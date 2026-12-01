import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

from core.functions.logging.logger import log_info, log_error
from core.functions.memory.planner_agent_memory.planner_runtime.planner_queue import (
    add_to_queue,
    get_next_projects,
    mark_processed
)
from core.functions.agents.planner_agent.v3.goal_memory_handler import GoalMemoryHandler
# -------- SAFE GLOBAL store_pattern --------
try:
    from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import store_pattern
except Exception:
    def store_pattern(*args, **kwargs):
        pass
    
    
    
# --- config ---
SLEEP_INTERVAL = 60
MAX_PROJECTS_PER_CYCLE = 5
MAX_WORKERS = 3
MAX_RETRIES = 2

_retry_tracker = {}
_retry_lock = threading.Lock() 

def _get_identifier(item):
    if not isinstance(item, dict):
        return f"invalid_{id(item)}"
    val = (
        item.get("task_id")
        or item.get("goal_id")
        or item.get("project_name")
        or item.get("goal_title")
    )

    if isinstance(val, str) and val.strip():
        return val.strip()

    return f"unknown_{id(item)}"


def _get_self_identity():
    try:
        from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import get_top_patterns
        patterns = get_top_patterns(limit=50)

        identity = {
            "dominant_modes": {},
            "dominant_roles": {},
            "avg_confidence": 0
        }

        scores = []

        for p in patterns:
            if not isinstance(p, dict):
                continue

            # modes
            for f in p.get("features", []):
                identity["dominant_modes"][f] = identity["dominant_modes"].get(f, 0) + 1

            # roles
            if p.get("type") in ["leader", "worker", "evaluator"]:
                r = p.get("type")
                identity["dominant_roles"][r] = identity["dominant_roles"].get(r, 0) + 1

            scores.append(p.get("confidence", 0))

        if scores:
            identity["avg_confidence"] = sum(scores) / len(scores)

        return identity

    except Exception as e:
        log_error(f"[DAEMON] Identity load failed → {e}")
        return {}
    
    
def _normalize_features(features):
    if not isinstance(features, list):
        return []
    clean = []
    for f in features:
        if not isinstance(f, str):
            continue
        f = f.strip().lower()
        if f:
            clean.append(f)

    seen = set()
    result = []
    for f in clean:
        if f not in seen:
            seen.add(f)
            result.append(f)

    return result

def _detect_identity_drift(current_identity):
    try:
        from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import get_top_patterns
        history = get_top_patterns(limit=20)

        past_roles = {}
        for p in history:
            if p.get("type") in ["leader", "worker", "evaluator", "identity"]:
                for f in p.get("features", []):
                    past_roles[f] = past_roles.get(f, 0) + 1

        drift_score = 0

        for role, count in current_identity.get("dominant_roles", {}).items():
            past = past_roles.get(role, 0)
            drift_score += abs(count - past)

        return drift_score

    except Exception as e:
        log_error(f"[DAEMON] Drift detection failed → {e}")
        return 0
    
def _get_priority(item):
    if not isinstance(item, dict):
        return 1

    base = 1

    if item.get("type") == "goal":
        base += 5

    try:
        base += int(item.get("priority", 1))
    except Exception:
        pass

    # -------- LEARNING BOOST (SAFE) --------
    try:
        from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import get_top_patterns
        patterns = get_top_patterns(limit=50)

        item_name = item.get("project_name") or item.get("goal_title")

        for p in patterns:
            if not isinstance(p, dict):
                continue

            if p.get("project_name") == item_name:
                base += int(p.get("confidence", 0))

    except Exception:
        pass
    
    # -------- INTENT PRIORITY BOOST --------
    try:
        from core.functions.memory.planner_agent_memory.planner_goals.goal_intent_store import get_goal_intent

        goal_id = item.get("goal_id")
        if goal_id:
            intent = get_goal_intent(goal_id) or {}

            base += int(intent.get("priority", 0) * intent.get("persistence", 1))

    except Exception:
        pass
    
    # -------- VALUE SYSTEM BOOST --------
    try:
        from core.functions.memory.planner_agent_memory.planner_values.value_system import evaluate_goal

        goal_title = item.get("goal_title") or item.get("project_name")
        if goal_title:
            base += int(evaluate_goal(goal_title))

    except Exception:
        pass

    # -------- BELIEF BOOST --------
    try:
        from core.functions.memory.planner_agent_memory.planner_values.belief_store import get_belief_score

        key = item.get("project_name") or item.get("goal_title")
        if key:
            base += int(get_belief_score(key))

    except Exception:
        pass

    return base


def _validate_plan(plan):
    if not isinstance(plan, dict):
        return False
    if not plan:
        return False
    if "steps" in plan and not isinstance(plan["steps"], list):
        return False
    return True


def _refine_plan(planner, prompt, plan):
    try:
        refine_prompt = f"""
Improve this plan:

Original Prompt:
{prompt}

Current Plan:
{plan}

Fix:
- missing steps
- unclear logic
- inefficiencies

Return STRICT JSON.
"""
        refined = planner.create_plan(refine_prompt)
        if isinstance(refined, dict) and refined:
            return refined
    except Exception:
        pass
    return plan


def _score_plan(plan):
    score = 0

    if "steps" in plan and isinstance(plan["steps"], list):
        score += min(len(plan["steps"]), 5)

    if "metadata" in plan:
        score += 2

    if isinstance(plan.get("strategy"), str) and plan["strategy"].strip():
        score += 1

    return score


def _build_self_state(plan, identifier):
    try:
        identity = _get_self_identity()

        state = {
            "current_task": identifier,
            "confidence": plan.get("confidence_score"),
            "complexity": len(plan.get("steps", [])),
            "strategy": plan.get("strategy_mode"),
            "structure_mode": plan.get("structure", {}).get("mode"),
            "identity": identity
        }

        return state

    except Exception as e:
        log_error(f"[DAEMON] Self state build failed → {e}")
        return {}
    

def _handle_failure(identifier, item):
    with _retry_lock:
        count = _retry_tracker.get(identifier, 0)

        if count < MAX_RETRIES:
            _retry_tracker[identifier] = count + 1
            should_retry = True
        else:
            _retry_tracker.pop(identifier, None)
            should_retry = False

    try:        
        item_type = item.get("type", "unknown") if isinstance(item, dict) else "unknown"
        
        store_pattern({
            "project_name": str(identifier) + "_failed",
            "features": [],
            "type": item_type,
            "success": False,
            "confidence": 0
        })
        
        # -------- NEGATIVE BELIEF --------
        try:
            from core.functions.memory.planner_agent_memory.planner_values.belief_store import reinforce_belief
            reinforce_belief(identifier, -1)
        except Exception:
            pass
        
        # -------- FAILURE FEEDBACK --------
        try:
            store_pattern({
                "project_name": str(identifier) + "_failure_reason",
                "features": ["retry_limit_hit"],
                "type": item_type,
                "success": False,
                "confidence": 0
            })

        except Exception:
            pass
        try:
            from core.functions.memory.planner_agent_memory.planner_learning.feature_scorer import update_feature_score
            update_feature_score(item.get("features", []), success=False)
        except Exception:
            pass

    except Exception:
        pass

    if should_retry:
        add_to_queue(item)
        with _retry_lock:
            current = _retry_tracker.get(identifier, 1)

        log_info(f"[DAEMON] Retrying {identifier} ({current})")
    else:
        mark_processed(identifier)
        log_error(f"[DAEMON] Dropped after retries → {identifier}")


def _generate_emergent_roles(identifier):
    try:
        from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import get_top_patterns
        patterns = get_top_patterns(limit=50)

        roles = set()

        for p in patterns:
            if not isinstance(p, dict):
                continue

            name = str(p.get("project_name", ""))

            if identifier in name:
                # extract semantic hint
                if "optimize" in name:
                    roles.add("optimizer")
                elif "debug" in name:
                    roles.add("debugger")
                elif "analyze" in name:
                    roles.add("analyst")
                elif "scale" in name:
                    roles.add("scaler")

        return list(roles)

    except Exception as e:
        log_error(f"[DAEMON] Emergent role generation failed → {e}")
        return []


def _spawn_sub_agents(plan, parent_id):
    try:
        from core.functions.agents.planner_agent.v3.agent_spawner import spawn_agent

        structure = plan.get("structure", {})
        max_agents = structure.get("max_agents", 5)

        steps = plan.get("steps", [])
        if not isinstance(steps, list):
            return

        emergent_roles = _generate_emergent_roles(parent_id)

        for idx, step in enumerate(steps[:max_agents]):
            if not isinstance(step, dict):
                continue

            # -------- ROLE ASSIGNMENT --------
            if idx == 0:
                role = "leader"
            elif idx == len(steps[:max_agents]) - 1:
                role = "evaluator"
            else:
                role = "worker"

            # -------- EMERGENT ROLE OVERRIDE --------
            if emergent_roles:
                role = emergent_roles[idx % len(emergent_roles)]

            spawn_agent({
                "agent_id": f"{parent_id}_agent_{idx}",
                "task": step,
                "parent": parent_id,
                "role": role,
                "mode": structure.get("mode", "default"),
                "emergent": True if emergent_roles else False
            })

    except Exception as e:
        log_error(f"[DAEMON] Agent spawning failed → {e}")
        
        
def _collect_agent_outputs(parent_id):
    try:
        from core.functions.agents.planner_agent.v3.agent_comm import get_agent_outputs

        results = get_agent_outputs(parent_id)

        if not isinstance(results, list):
            return []

        return [r for r in results if isinstance(r, dict)]

    except Exception as e:
        log_error(f"[DAEMON] Agent output collection failed → {e}")
        return []
    

def _evolve_structure(plan, identifier):
    try:
        from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import get_top_patterns
        patterns = get_top_patterns(limit=50)

        # -------- ANALYZE PERFORMANCE --------
        success_scores = [
            p.get("confidence", 0)
            for p in patterns
            if isinstance(p, dict)
            and isinstance(p.get("confidence", 0), (int, float))
            and identifier in str(p.get("project_name", ""))
        ]

        avg_score = sum(success_scores) / len(success_scores) if success_scores else 0

        # -------- ADAPT STRUCTURE --------
        if avg_score < 2:
            mode = "exploration"
            max_agents = 3
        elif avg_score < 4:
            mode = "balanced"
            max_agents = 5
        else:
            mode = "exploitation"
            max_agents = 7

        return {
            "mode": mode,
            "max_agents": max_agents
        }

    except Exception as e:
        log_error(f"[DAEMON] Structure evolution failed → {e}")
        return {"mode": "default", "max_agents": 5}


def _mutate_strategy(plan):
    try:
        # 🚫 DO NOT override if already conservative (safety lock)
        if plan.get("strategy_mode") == "conservative":
            return plan

        strategy = str(plan.get("strategy", "")).lower()

        if "fast" in strategy:
            plan["strategy_mode"] = "aggressive"
        elif "safe" in strategy:
            plan["strategy_mode"] = "conservative"
        else:
            plan["strategy_mode"] = "adaptive"

        return plan

    except Exception as e:
        log_error(f"[DAEMON] Strategy mutation failed → {e}")
        return plan

def _store_self_snapshot(identifier, plan):
    
    try:
        store_pattern({
            "project_name": f"{identifier}_self_state",
            "features": [
                str(plan.get("strategy_mode")),
                str(plan.get("structure", {}).get("mode"))
            ],
            "type": "self_state",
            "success": True,
            "confidence": plan.get("confidence_score", 0)
        })

    except Exception as e:
        log_error(f"[DAEMON] Self snapshot failed → {e}")
        
        
def run_daemon(planner):

    if planner is None:
        raise ValueError("Planner instance required")

    log_info("Planner daemon started")

    goal_handler = GoalMemoryHandler()
    seen = set()
    
    # if len(seen) > 10000:
    #     seen.clear()

    def process_item(item):
        identifier = _get_identifier(item)

        try:
            strategy_fn = None
            try:
                from core.functions.memory.planner_agent_memory.planner_strategy.strategy_engine import generate_strategy as strategy_fn
            except Exception as e:
                log_error(f"[DAEMON] Strategy engine import failed → {e}")
    
            item_type = str(item.get("type", "project")).lower() if isinstance(item, dict) else "project"
            # -------- ENSURE FEATURES FOR ALL FLOWS --------
            features = item.get("features", [])
            if not isinstance(features, list):
                features = []

            log_info(f"[DAEMON] Processing {item_type} → {identifier}")
            
            # -------- VALUE-BASED FILTER --------
            try:
                from core.functions.memory.planner_agent_memory.planner_values.value_system import evaluate_goal

                title = item.get("goal_title") or item.get("project_name")
                value_score = evaluate_goal(title)

                if value_score < 0.5:
                    log_info(f"[DAEMON] Rejected by value system → {identifier}")
                    mark_processed(identifier)
                    return

            except Exception:
                pass

            # -------- GOAL --------
            if item_type == "goal":

                goal_id = item.get("goal_id")

                # ✅ allow auto-generated goals
                if not goal_id and not item.get("auto_generated"):
                    _handle_failure(identifier, item)
                    return

                goal = goal_handler.get_goal(goal_id) if goal_id else {
                    "title": item.get("goal_title") or "Autonomous system improvement"
                }
                
                features = _normalize_features(item.get("features", []))
                item["features"] = features

                if not goal:
                    _handle_failure(identifier, item)
                    return

                # only update real goals
                if goal_id:
                    try:
                        goal_handler.update_status(goal_id, "running")
                    except Exception as e:
                        log_error(f"[DAEMON] Goal status update failed → {e}")

                # -------- INTENT FORMATION --------
                try:
                    from core.functions.memory.planner_agent_memory.planner_goals.goal_intent_store import set_goal_intent

                    set_goal_intent(
                        goal_id or identifier,
                        priority=5,
                        persistence=1.0
                    )
                except Exception as e:
                    log_error(f"[DAEMON] Intent creation failed → {e}")
                    
                prompt = f"""
Expand and improve this goal:

Goal: {goal.get("title")}

Generate:
- sub tasks
- execution strategy
- improvements

Return STRICT JSON.
"""

            # -------- PROJECT --------
            else:
                project_name = item.get("project_name") if isinstance(item, dict) else "unknown"
                from core.functions.memory.planner_agent_memory.planner_memory.feature_extractor import extract_features

                parsed_context = {
                    "files": item.get("files", []),
                    "folders": item.get("folders", []),
                    "metadata": item
                }

                features = extract_features(parsed_context)
                features = _normalize_features(features)
                item["features"] = features
                item_type_val = item.get("type", "") if isinstance(item, dict) else ""

                prompt = f"""
Improve this project:

Project Name: {project_name}
Features: {features}
Type: {item_type_val}

Suggest:
- missing features
- performance improvements
- scalability upgrades
- best practices

Return STRICT JSON.
"""         
            
            from core.functions.memory.planner_agent_memory.planner_memory.knowledge_graph import get_related

            related = get_related(identifier)
            if related:
                prompt += f"\n\nRelated Knowledge:\n{related}"

            from core.functions.memory.planner_agent_memory.planner_intelligence.context_builder import build_context
            from core.functions.memory.planner_agent_memory.planner_learning.feature_scorer import get_feature_importance

            scores = get_feature_importance(features)
            context = build_context({"features": features}, scores)

            prompt += f"\n\nPrioritized Features: {context.get('prioritized_features')}"
            
            pe = None
            # -------- MULTI-STAGE PLANNING --------
            try:
                from core.functions.memory.planner_agent_memory.planner_intelligence.doc_parser import DocParser
                from core.functions.memory.planner_agent_memory.planner_intelligence.github_scraper import GitHubScraper
                from core.functions.memory.planner_agent_memory.planner_intelligence.trend_analyzer import TrendAnalyzer
                from core.functions.memory.planner_agent_memory.planner_intelligence.fusion_engine import FusionEngine

                doc = DocParser()
                git = GitHubScraper()
                trend = TrendAnalyzer()
                fusion = FusionEngine()

                sources = {
                    "docs": doc.parse(features),
                    "github": git.fetch(features),
                    "trends": trend.analyze(features)
                }

                fused = fusion.combine(sources)

                if fused:
                    prompt += f"\n\nAdditional Intelligence:\n{fused}"
                
                from core.functions.memory.planner_agent_memory.planner_learning.prompt_evolution import PromptEvolution

                pe = PromptEvolution()
                prompt = pe.evolve_prompt(prompt)
                    
                plan = planner.create_plan(prompt)
                if not isinstance(plan, dict) or not plan:
                    _handle_failure(identifier, item)
                    return
                
            except Exception as e:
                log_error(f"[DAEMON] Planner failed → {e}")
                _handle_failure(identifier, item)
                return

            if not _validate_plan(plan):
                log_info(f"[DAEMON] Refining invalid plan → {identifier}")
                plan = _refine_plan(planner, prompt, plan)

            if not _validate_plan(plan):
                log_error(f"[DAEMON] Plan rejected → {identifier}")
                _handle_failure(identifier, item)
                return

            plan = _refine_plan(planner, prompt, plan)
            
            # -------- VALUE SCORING --------
            try:
                from core.functions.memory.planner_agent_memory.planner_values.value_system import evaluate_goal

                title = item.get("goal_title") or item.get("project_name")
                plan["goal_value_score"] = evaluate_goal(title)

            except Exception:
                plan["goal_value_score"] = 0

            # -------- INTERNET KNOWLEDGE --------
            try:
                from core.functions.research.knowledge_fetcher import fetch_external_knowledge

                extra_knowledge = fetch_external_knowledge(prompt)

                if isinstance(extra_knowledge, dict):
                    plan["external_knowledge"] = extra_knowledge

            except Exception as e:
                log_error(f"[DAEMON] External knowledge failed → {e}")
    
            confidence_score = _score_plan(plan)
            plan["confidence_score"] = confidence_score
            
            try:
                if pe:
                    pe.record_prompt(prompt, success=True, score=confidence_score)
            except Exception:
                pass

            # -------- STRATEGY --------
            strategy = strategy_fn(plan) if (strategy_fn and isinstance(plan, dict)) else {}            
            plan["strategy"] = strategy
            plan["strategy_mode"] = strategy.get("strategy_mode", "adaptive")   # ← ADD THIS LINE
            plan["daemon_metadata"] = {
                "source": identifier,
                "type": item_type,
                "auto_generated": True,
                "strategy": strategy,
                "execution_mode": "hierarchical",
                "spawned_agents": len(plan.get("steps", [])),
                "roles": {
                    "leader": 1,
                    "workers": max(len(plan.get("steps", [])) - 2, 0),
                    "evaluator": 1 if len(plan.get("steps", [])) > 1 else 0
                },
                "communication_enabled": True,
                "collaboration_mode": "hierarchical_control",
                "structure_mode": plan.get("structure", {}).get("mode"),
                "adaptive_scaling": True
            }
            
            if not isinstance(plan.get("strategy_mode"), str):
                plan["strategy_mode"] = "adaptive"
            
            
            # -------- SELF AWARENESS --------
            try:
                self_state = _build_self_state(plan, identifier)
            except Exception as e:
                log_error(f"[DAEMON] Self awareness failed → {e}")
                self_state = {}

            plan["self_awareness"] = {
                "state": self_state,
                "reflection": {
                    "performance": plan.get("confidence_score"),
                    "efficiency": len(plan.get("steps", [])),
                    "adaptation_mode": plan.get("structure", {}).get("mode")
                }
            }
        
        
            # -------- IDENTITY STABILITY CHECK --------
            try:
                drift = _detect_identity_drift((self_state or {}).get("identity") or {})

                plan["identity_stability"] = {
                    "drift_score": drift,
                    "status": "unstable" if drift > 5 else "stable"
                }

                if drift > 5:
                    plan["strategy_mode"] = "conservative"
                    log_info("[DAEMON] Identity drift detected → forcing conservative mode")

            except Exception as e:
                log_error(f"[DAEMON] Identity stability failed → {e}")
            
            # -------- STRATEGY MUTATION (POST-IDENTITY) --------
            plan = _mutate_strategy(plan)
            
            
            # -------- IDENTITY TRAJECTORY --------
            try:

                roles = (self_state or {}).get("identity", {}).get("dominant_roles", {})
                identity_features = list(roles.keys()) if roles else []

                if identity_features:
                    store_pattern({
                        "project_name": f"{identifier}_identity_trace",
                        "features": identity_features,
                        "type": "identity",
                        "success": True,
                        "confidence": plan.get("confidence_score", 0)
                    })

            except Exception as e:
                log_error(f"[DAEMON] Identity trajectory failed → {e}")

    
            # -------- STRUCTURE EVOLUTION --------
            try:
                structure = _evolve_structure(plan, identifier)
                plan["structure"] = structure
                
                try:
                    _store_self_snapshot(identifier, plan)
                except Exception as e:
                    log_error(f"[DAEMON] Snapshot call failed → {e}")
                
            except Exception as e:
                log_error(f"[DAEMON] Structure injection failed → {e}")
            
            # -------- AGENT SPAWNING --------
            try:
                
                # -------- IDENTITY ALIGNMENT FILTER --------
                try:
                    identity = (self_state or {}).get("identity", {})
                    dominant_roles = identity.get("dominant_roles", {})

                    if plan.get("identity_stability", {}).get("status") == "stable":
                        if dominant_roles:
                            top_role = max(dominant_roles, key=dominant_roles.get)

                            if top_role == "evaluator":
                                plan["strategy_mode"] = "conservative"
                            elif top_role == "leader":
                                plan["strategy_mode"] = "aggressive"
                            elif top_role == "worker":
                                plan["strategy_mode"] = "balanced"

                except Exception as e:
                    log_error(f"[DAEMON] Identity alignment failed → {e}")
                    
                _spawn_sub_agents(plan, identifier)
                
                # -------- AGENT COMMUNICATION --------
                try:
                    agent_results = _collect_agent_outputs(identifier)

                    if agent_results:
                        plan["agent_outputs"] = agent_results
                        
                        # -------- EMERGENT ROLE LEARNING --------
                        try:
                            roles = [r.get("role") for r in agent_results if isinstance(r, dict)]

                            store_pattern({
                                "project_name": f"{identifier}_emergent_roles",
                                "features": _normalize_features(roles),
                                "type": "emergent_role",
                                "success": True,
                                "confidence": confidence_score
                            })

                        except Exception as e:
                            log_error(f"[DAEMON] Emergent role learning failed → {e}")

                        # merge insights into plan
                        leader_outputs = []
                        worker_outputs = []
                        evaluator_outputs = []

                        for r in agent_results:
                            if not isinstance(r, dict):
                                continue

                            role = r.get("role")

                            if role == "leader":
                                leader_outputs.append(r.get("result"))
                            elif role == "evaluator":
                                evaluator_outputs.append(r.get("result"))
                            else:
                                worker_outputs.append(r.get("result"))

                        plan["collaborative_insights"] = {
                            "leader": leader_outputs,
                            "workers": worker_outputs,
                            "evaluation": evaluator_outputs
                        }
                        
                        try:
                            from core.functions.memory.planner_agent_memory.planner_memory.knowledge_graph import get_related
                            plan["related_context"] = get_related(identifier)
                        except Exception:
                            pass
                        
                        insights = [
                            str(r.get("result"))
                            for r in agent_results
                            if isinstance(r, dict) and r.get("result")
                        ]
                        plan["agent_insight_summary"] = insights[:5]

                except Exception as e:
                    log_error(f"[DAEMON] Agent communication failed → {e}")
            except Exception as e:
                log_error(f"[DAEMON] Spawn failed → {e}")

            # -------- STRUCTURE LEARNING --------
            try:
                store_pattern({
                    "project_name": f"{identifier}_structure",
                    "features": [plan.get("structure", {}).get("mode")],
                    "type": "structure",
                    "success": True,
                    "confidence": confidence_score
                })
            except Exception as e:
                log_error(f"[DAEMON] Structure learning failed → {e}")
            
            # -------- AGENT LEARNING --------
            try:
                if "agent_outputs" in plan:
                    for r in plan["agent_outputs"]:
                        if not isinstance(r, dict):
                            continue

                        store_pattern({
                            "project_name": f"{identifier}_{r.get('role', 'agent')}",
                            "features": _normalize_features(r.get("features", [])),
                            "type": r.get("role", "agent"),
                            "success": True,
                            "confidence": r.get("confidence", 1)
                        })

            except Exception as e:
                log_error(f"[DAEMON] Agent learning failed → {e}")
    
            try:
                metadata = plan.get("metadata") or {}
                meta_features = _normalize_features(metadata.get("features", []))

                store_pattern({
                    "project_name": str(identifier) + "_improved",
                    "features": meta_features,
                    "type": item_type
                })

                store_pattern({
                    "project_name": str(identifier) + "_result",
                    "features": meta_features,
                    "type": item_type,
                    "success": True,
                    "confidence": confidence_score
                })
                
                # -------- BELIEF REINFORCEMENT --------
                try:
                    from core.functions.memory.planner_agent_memory.planner_values.belief_store import reinforce_belief

                    reinforce_belief(identifier, confidence_score)

                except Exception as e:
                    log_error(f"[DAEMON] Belief update failed → {e}")

            except Exception as e:
                log_error(f"[DAEMON] Store failed → {e}")
                

            # -------- GOAL COMPLETE --------
            if item_type == "goal":
                try:
                    goal_handler.add_feedback(item.get("goal_id"), "Processed in daemon")
                    goal_handler.update_status(item.get("goal_id"), "completed")
                except Exception as e:
                    log_error(f"[DAEMON] Goal post-update failed → {e}")

            # -------- META REFLECTION --------
            try:
                reflection = {
                    "complexity": len(plan.get("steps", [])),
                    "agents_used": plan.get("daemon_metadata", {}).get("spawned_agents"),
                    "mode": plan.get("structure", {}).get("mode"),
                    "strategy": plan.get("strategy_mode"),
                    "value_alignment": plan.get("goal_value_score"),
                }

                try:
                    from core.functions.memory.planner_agent_memory.planner_goals.goal_intent_store import get_goal_intent

                    intent = get_goal_intent(item.get("goal_id")) or {}

                    reflection["intent"] = intent

                except Exception:
                    pass

                plan["self_reflection"] = reflection

            except Exception as e:
                log_error(f"[DAEMON] Reflection failed → {e}")

            from core.functions.memory.planner_agent_memory.planner_learning.feature_scorer import update_feature_score

            update_feature_score(item.get("features", []), success=True)

            mark_processed(identifier)
            
            # -------- SELF EVOLUTION --------
            try:
                from core.functions.agents.planner_agent.v3.self_evolver import SelfEvolver

                evolver = SelfEvolver()
                try:
                    drift = plan.get("identity_stability", {}).get("drift_score", 0)

                    if drift < 10:
                        evolver.evolve(plan)
                    else:
                        log_info("[DAEMON] Evolution blocked due to identity instability")

                except Exception as e:
                    log_error(f"[DAEMON] Evolution control failed → {e}")

            except Exception as e:
                log_error(f"[DAEMON] Evolution failed → {e}")
    
            with _retry_lock:
                _retry_tracker.pop(identifier, None)
            log_info(f"[DAEMON] Completed → {identifier}")

        except Exception as e:
            log_error(f"[DAEMON] Item failed → {e}")
            _handle_failure(identifier, item)
            
    
    
    try:
        items = []
        while True:
            executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)
            try:
                from core.functions.memory.planner_agent_memory.planner_memory.project_registry import load_registry

                registry = load_registry()

                if registry:
                    for project in registry:
                        name = project.get("project_name")
                        if isinstance(name, str) and name not in seen:
                            add_to_queue({**project, "_source": "registry"})
                            seen.add(name)
                            
                            if len(seen) > 10000:
                                seen.clear()

                goals = goal_handler.get_pending_goals()

                for goal in goals:
                    add_to_queue({
                        "goal_title": goal.get("title"),
                        "goal_id": goal.get("id"),
                        "type": "goal"
                    })

                items = get_next_projects(MAX_PROJECTS_PER_CYCLE)
                
                # -------- SELF-GENERATED GOALS --------
                try:
                    from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import get_top_patterns
                    patterns = get_top_patterns(limit=50)

                    for p in patterns:
                        if not isinstance(p, dict):
                            continue

                        confidence = p.get("confidence", 0)

                        if confidence < 2:
                            continue

                        auto_goal = {
                            "goal_title": f"Long-term optimization of {p.get('project_name')}",
                            "priority": int(p.get("confidence", 1)) + 2,
                            "goal_id": f"auto_{p.get('project_name')}",
                            "type": "goal",
                            "auto_generated": True
                        }

                        add_to_queue(auto_goal)

                except Exception as e:
                    log_error(f"[DAEMON] Self-goal generation failed → {e}")

                if not items:
                    log_info("[DAEMON] No eligible work")
                    time.sleep(SLEEP_INTERVAL)
                    continue

                # -------- INTENT FILTERING --------
                try:
                    from core.functions.memory.planner_agent_memory.planner_goals.goal_intent_store import get_goal_intent

                    def intent_score(item):
                        gid = item.get("goal_id")
                        if not gid:
                            return 0
                        intent = get_goal_intent(gid) or {}
                        return intent.get("priority", 0) * intent.get("persistence", 1)

                    items = sorted(items, key=lambda x: (_get_priority(x) + intent_score(x)), reverse=True)

                except Exception:
                    items = sorted(items, key=_get_priority, reverse=True)

                futures = [executor.submit(process_item, item) for item in items]

                for f in as_completed(futures):
                    try:
                        f.result()
                    except Exception as e:
                        log_error(f"[DAEMON] Thread error → {e}")
                executor.shutdown(wait=True)
            except Exception as e:
                log_error(f"[DAEMON] Cycle error → {e}")
                
            # -------- INTENT DECAY --------
            try:
                from core.functions.memory.planner_agent_memory.planner_goals.goal_intent_store import decay_intents
                decay_intents()
            except Exception as e:
                log_error(f"[DAEMON] Intent decay failed → {e}")

            sleep_time = min(30, 5 + len(items)) if items else SLEEP_INTERVAL            
            time.sleep(sleep_time)

    finally:
        try:
            executor.shutdown(wait=True)
        except Exception:
            pass
        
class PlannerDaemon:
    def __init__(self, planner, queue):
        self.planner = planner
        self.local_queue = queue
        self.running = False

    def start(self):
        if self.running:
            return

        self.running = True
        thread = threading.Thread(
            target=self._loop,
            daemon=True,
            name="PlannerDaemonThread"
        )
        thread.start()
        log_info("[DAEMON] Planner started")

    def stop(self):
        self.running = False

    def _loop(self):
        while self.running:
            job = None
            try:
                try:
                    job = self.local_queue.get(timeout=1)
                except Exception:
                    continue

                if job:
                    log_info("[DAEMON] Processing job")

                    
                    # -------- STRATEGY GENERATION --------
                    strategy_fn = None
                    try:
                        from core.functions.memory.planner_agent_memory.planner_strategy.strategy_engine import generate_strategy as strategy_fn
                    except Exception as e:
                        log_error(f"[DAEMON] Strategy engine import failed → {e}")
    
                    prompt = f"""
                    Process this adhoc job:

                    {job}

                    Return STRICT JSON plan.
                    """
                    from core.functions.memory.planner_agent_memory.planner_learning.prompt_evolution import PromptEvolution
                    pe = PromptEvolution()
                    prompt = pe.evolve_prompt(prompt)

                    plan = self.planner.create_plan(prompt)

                    if not isinstance(plan, dict) or not plan:
                        continue

                    confidence_score = _score_plan(plan)
                    plan["confidence_score"] = confidence_score
                    
                    try:
                        if pe:
                            pe.record_prompt(prompt, success=True, score=confidence_score)
                    except Exception:
                        pass

                    from core.functions.memory.planner_agent_memory.planner_learning.feature_scorer import update_feature_score

                    features = job.get("features", []) if isinstance(job, dict) else []
                    update_feature_score(features, success=True)

                    # -------- VALUE SCORING --------
                    if not isinstance(plan, dict):
                        continue

                    try:
                        from core.functions.memory.planner_agent_memory.planner_values.value_system import evaluate_goal

                        title = job.get("goal_title") or job.get("project_name")
                        plan["goal_value_score"] = evaluate_goal(title)

                    except Exception:
                        plan["goal_value_score"] = 0
                        
            
                    # -------- LOCAL AGENT COMMUNICATION --------
                    try:
                        from core.functions.agents.planner_agent.v3.agent_comm import get_agent_outputs

                        results = get_agent_outputs("planner_daemon_queue")

                        if isinstance(results, list) and results:
                            plan["agent_outputs"] = results

                    except Exception as e:
                        log_error(f"[DAEMON] Local agent communication failed → {e}")
                        
                    if isinstance(plan, dict) and plan:
                        strategy = strategy_fn(plan) if (strategy_fn and isinstance(plan, dict)) else {}                        
                        plan["strategy"] = strategy
                        plan["strategy_mode"] = strategy.get("strategy_mode", "adaptive")   # ← ADD
                        plan = _mutate_strategy(plan)

                        plan["daemon_metadata"] = {
                            "source": "planner_daemon_queue",
                            "type": "adhoc",
                            "auto_generated": True,
                            "strategy": strategy
                        }

                        metadata = plan.get("metadata") or {}
                        features = _normalize_features(metadata.get("features", []))

                        store_pattern({
                            "project_name": "adhoc_job",
                            "features": features,
                            "type": "adhoc"
                        })
                        
                        # -------- LOCAL EVOLUTION --------
                        try:
                            from core.functions.agents.planner_agent.v3.self_evolver import SelfEvolver

                            evolver = SelfEvolver()
                            evolver.evolve(plan)

                        except Exception as e:
                            log_error(f"[DAEMON] Local evolution failed → {e}")

                # except Exception as e:
                #     log_error(f"[DAEMON] PlannerDaemon processing failed → {e}")

            except Exception as e:
                log_error(f"[DAEMON] Failed → {e}")

            finally:
                if job is not None:
                    try:
                        self.local_queue.task_done()
                    except Exception:
                        pass

            time.sleep(2)
            
            
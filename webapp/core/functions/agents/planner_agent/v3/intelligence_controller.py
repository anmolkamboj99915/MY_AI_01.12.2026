import uuid
from core.functions.logging.logger import log_info, log_error

from core.functions.memory.planner_agent_memory.planner_intelligence.github_scraper import GitHubScraper
from core.functions.memory.planner_agent_memory.planner_intelligence.doc_parser import DocParser
from core.functions.memory.planner_agent_memory.planner_intelligence.trend_analyzer import TrendAnalyzer
from core.functions.memory.planner_agent_memory.planner_intelligence.fusion_engine import FusionEngine
from ..v4.graph_models import TaskNode


class IntelligenceController:

    def __init__(self):
        try:
            self.github = GitHubScraper()
        except Exception as e:
            log_error(f"[INTEL] GitHubScraper init failed → {e}")
            self.github = None

        try:
            self.docs = DocParser()
        except Exception as e:
            log_error(f"[INTEL] DocParser init failed → {e}")
            self.docs = None

        try:
            self.trends = TrendAnalyzer()
        except Exception as e:
            log_error(f"[INTEL] TrendAnalyzer init failed → {e}")
            self.trends = None

        try:
            self.fusion = FusionEngine()
        except Exception as e:
            log_error(f"[INTEL] FusionEngine init failed → {e}")
            self.fusion = None

    def gather(self, context):
        try:
            if not isinstance(context, dict):
                return {}

            # normalize features safely (preserve order + dedupe)
            raw_features = context.get("features", [])
            if not isinstance(raw_features, list):
                raw_features = []

            features = []
            seen = set()
            for f in raw_features:
                if isinstance(f, str):
                    f_clean = f.strip().lower()
                    if f_clean and f_clean not in seen:
                        seen.add(f_clean)
                        features.append(f_clean)

            project_type = context.get("type", "")
            if isinstance(project_type, str):
                project_type = project_type.strip().lower()
            else:
                project_type = ""

            github_data = {}
            doc_data = {}
            trend_data = {}

            # ---------------- GITHUB ----------------
            try:
                if self.github:
                    result = self.github.fetch(features, project_type)
                    if isinstance(result, dict):
                        github_data = result
            except Exception as e:
                log_error(f"[INTEL] GitHub fetch failed → {e}")

            # ---------------- DOCS ----------------
            try:
                if self.docs:
                    result = self.docs.parse(features, project_type)
                    if isinstance(result, dict):
                        doc_data = result
            except Exception as e:
                log_error(f"[INTEL] Doc parse failed → {e}")

            # ---------------- TRENDS ----------------
            try:
                if self.trends:
                    result = self.trends.analyze(features)
                    if isinstance(result, dict):
                        trend_data = result
            except Exception as e:
                log_error(f"[INTEL] Trend analysis failed → {e}")

            # ---------------- FUSION ----------------
            fused = {}
            try:
                if self.fusion:
                    result = self.fusion.combine({
                        "github": github_data,
                        "docs": doc_data,
                        "trends": trend_data
                    })
                    if isinstance(result, dict):
                        fused = result
            except Exception as e:
                log_error(f"[INTEL] Fusion failed → {e}")

            if fused:
                log_info("[INTEL] Intelligence gathered")
            else:
                log_info("[INTEL] No useful intelligence generated")

            return fused

        except Exception as e:
            log_error(f"[INTEL] Gather failed → {e}")
            return {}
        
    # ---------------------------
    # GRAPH ENHANCEMENT (NEW)
    # ---------------------------

    def enhance_graph(self, task_graph, context):
        try:
            if not task_graph or not hasattr(task_graph, "get_all_nodes"):
                return task_graph

            intelligence = self.gather(context)

            if not intelligence:
                return task_graph

            nodes = task_graph.get_all_nodes()
            if not nodes:
                return task_graph
            
            def _safe_id(node):
                return getattr(node, "task_id", getattr(node, "id", None))
            
            # ---------------------------
            # RULE 1: ENSURE TEST STEP EXISTS
            # ---------------------------
            intel_patterns = intelligence.get("patterns", {}) if isinstance(intelligence, dict) else {}

            recommended_steps = []

            # ---------------------------
            # INTELLIGENCE-DRIVEN STEP INJECTION
            # ---------------------------
            if isinstance(intel_patterns, dict):
                steps = intel_patterns.get("required_steps", [])

                if isinstance(steps, str):
                    steps = [steps]

                if isinstance(steps, (list, tuple, set)):
                    recommended_steps.extend([s for s in steps if isinstance(s, str)])

            # fallback minimal safety
            if not recommended_steps:
                recommended_steps = ["testing", "deployment"]

            for step in recommended_steps:
                if not isinstance(step, str):
                    continue

                step_clean = step.strip()
                if not step_clean:
                    continue

                step_lower = step_clean.lower()

                nodes = task_graph.get_all_nodes()  # 🔥 refresh
                existing_names = [
                    str(getattr(n, "name", "")).strip().lower()
                    for n in nodes
                    if getattr(n, "name", None)
                ]

                exists = any(
                    name == step_lower or step_lower in name.replace("-", " ").replace("_", " ").split()
                    for name in existing_names
                )

                depends = []

                recent_nodes = nodes[-2:] if len(nodes) >= 2 else nodes[-1:] if nodes else []

                for n in recent_nodes:
                    nid = _safe_id(n)
                    if isinstance(nid, str) and nid.strip():
                        depends.append(nid)

                if not exists:
                    try:
                        task_graph.add_node(
                            TaskNode(
                                task_id=f"auto_{step_lower}_{uuid.uuid4().hex[:8]}",
                                name=step_clean.capitalize(),
                                depends_on=depends,
                                task_type="enhancement"
                            )
                        )
                    except Exception:
                        continue
            
            nodes = task_graph.get_all_nodes()
            
            # ---------------------------
            # RULE 3: TREND-BASED ENHANCEMENT
            # ---------------------------
            trend_features = intelligence.get("trends", [])

            if isinstance(trend_features, str):
                trend_features = [trend_features]

            if not isinstance(trend_features, (list, tuple, set)):
                trend_features = []

            if isinstance(trend_features, (list, tuple, set)):
                trend_features = list(trend_features)
                for item in trend_features[:3]:
                    nodes = task_graph.get_all_nodes()
                    if not isinstance(item, str):
                        continue
                    item_clean = item.strip().lower()
                    if not item_clean:
                        continue
                    exists = any(
                        item_clean == str(getattr(n, "name", "")).strip().lower()
                        for n in nodes
                        if getattr(n, "name", None)
                    )
                    
                    depends = []

                    recent_nodes = nodes[-2:] if len(nodes) >= 2 else nodes[-1:] if nodes else []

                    for n in recent_nodes:
                        nid = _safe_id(n)
                        if isinstance(nid, str) and nid.strip():
                            depends.append(nid)

                    if not exists:
                        try:
                            task_graph.add_node(
                                TaskNode(
                                    task_id=f"trend_{item_clean}_{uuid.uuid4().hex[:8]}",
                                    name=f"Integrate {item_clean}",
                                    depends_on=depends,
                                    task_type="enhancement"
                                )
                            )
                        except Exception:
                            continue

            nodes = task_graph.get_all_nodes()
            log_info("[INTEL] Graph enhanced")
            try:
                meta = getattr(task_graph, "metadata", None)

                if isinstance(meta, dict):
                    meta["intelligence"] = intelligence
                else:
                    try:
                        object.__setattr__(task_graph, "metadata", {"intelligence": intelligence})
                    except Exception:
                        pass
            except Exception as e:
                log_error(f"[INTEL] Metadata attach failed → {e}")

            return task_graph

        except Exception as e:
            log_error(f"[INTEL] Graph enhancement failed → {e}")
            return task_graph

    def enhance_prompt(self, base_prompt, context):
        try:
            if not isinstance(base_prompt, str):
                try:
                    base_prompt = str(base_prompt)
                except Exception:
                    base_prompt = ""

            intelligence = self.gather(context)

            if not intelligence:
                return base_prompt

            parts = []

            for key, value in intelligence.items():
                if not value:
                    continue

                text = str(value).strip()
                if not text:
                    continue

                # limit per block
                text = text[:1000]

                try:
                    key_name = str(key).replace("_", " ").upper()
                except Exception:
                    key_name = "UNKNOWN"

                parts.append(f"[{key_name}]:\n{text}")

            if not parts:
                return base_prompt

            intel_text = "\n\n".join(parts)

            # safe total truncation (avoid cutting mid-block)
            if len(intel_text) > 4000:
                intel_text = intel_text[:4000].rsplit("\n", 1)[0]

            enhanced = f"""
{base_prompt}

### IMPORTANT EXTERNAL INTELLIGENCE (USE THIS):
{intel_text}
"""

            return enhanced.strip()

        except Exception as e:
            log_error(f"[INTEL] Prompt enhancement failed → {e}")
            return base_prompt
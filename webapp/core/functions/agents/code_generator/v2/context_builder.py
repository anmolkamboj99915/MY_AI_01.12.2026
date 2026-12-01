from core.functions.logging.logger import log_info, log_error

from ..intelligence import (
    PlannerContextAdapter,
    TrendInjector,
    RepoPatternAdapter
)

from ..memory import (
    CodeMemory,
    PatternEngine,
    MistakeEngine
)


class ContextBuilder:
    """
    Central Context Builder for CodeGenerator (v2)
    """

    def __init__(self):
        self.planner_adapter = PlannerContextAdapter()
        self.trend_injector = TrendInjector()
        self.repo_adapter = RepoPatternAdapter()

        self.memory = CodeMemory()
        self.pattern_engine = PatternEngine()
        self.mistake_engine = MistakeEngine()

    def _normalize(self, items):
        return [
            str(i).lower().strip()
            for i in items
            if isinstance(i, str)
        ]

    def build_project_context(self, plan):
        try:
            context = self.planner_adapter.adapt(plan)

            if not isinstance(context, dict) or not context:
                log_error("[CONTEXT_BUILDER] Invalid planner context")
                return {}

            return context

        except Exception as e:
            log_error(f"[CONTEXT_BUILDER] Project context failed → {e}")
            return {}

    def build_file_context(self, project_context, file_path):
        try:
            if not isinstance(project_context, dict):
                return {}

            file_ctx = self.planner_adapter.get_file_context(
                project_context,
                file_path
            ) or {}

            # ✅ FIX 1: safe feature fallback
            raw_features = file_ctx.get("features")

            if not isinstance(raw_features, (list, tuple, set)):
                raw_features = project_context.get("features", [])

            if not isinstance(raw_features, (list, tuple, set)):
                raw_features = []

            features = self._normalize(raw_features)

            # ✅ FIX 2: safe retry hint
            retry_hint = project_context.get("retry_hint")
            if not isinstance(retry_hint, str):
                retry_hint = ""

            # ✅ FIX 3: avoid global leak (basic containment)
            if retry_hint and file_path not in retry_hint:
                retry_hint = ""

            # ---------------- MEMORY ----------------
            patterns = self.memory.get_patterns(features=features)
            mistakes = self.memory.get_mistakes()

            relevant_patterns = self.pattern_engine.extract_relevant_patterns(
                patterns, features
            )

            relevant_mistakes = self.mistake_engine.extract_relevant_mistakes(
                mistakes, features
            )

            pattern_guidance = self.pattern_engine.build_guidance(
                relevant_patterns,
                project_name=project_context.get("project_name")
            )

            code_hints = self.pattern_engine.extract_code_hints(relevant_patterns)
            hint_block = self.pattern_engine.build_hint_block(code_hints, file_path=file_path)

            mistake_prevention = self.mistake_engine.build_prevention(
                relevant_mistakes,
                file_path=file_path
            )

            risk_hints = self.mistake_engine.extract_risk_hints(relevant_mistakes)
            risk_block = self.mistake_engine.build_risk_block(risk_hints, file_path=file_path)

            # ✅ FIX 4: strict filtering
            memory_blocks = [
                b for b in [
                    pattern_guidance,
                    hint_block,
                    mistake_prevention,
                    risk_block
                ] if isinstance(b, str) and b.strip()
            ]
            memory_block = "\n\n".join(memory_blocks)

            # ---------------- INTELLIGENCE ----------------
            trends = self.trend_injector.inject(file_ctx)
            trend_block = self.trend_injector.build_prompt_block(trends, file_path=file_path)

            repo_patterns = self.repo_adapter.extract(
                features=features,
                project_type=project_context.get("project_name")
            )
            repo_block = self.repo_adapter.build_prompt_block(
                repo_patterns,
                project_name=project_context.get("project_name")
            )

            # ✅ FIX 5: ensure strings
            if not isinstance(trend_block, str):
                trend_block = ""

            if not isinstance(repo_block, str):
                repo_block = "" 
                
            related_files = file_ctx.get("related_files")
            if not isinstance(related_files, (list, tuple, set)):
                related_files = []

            final_context = {
                "file": file_path,
                "project_name": project_context.get("project_name"),
                "features": features,
                "strategy": file_ctx.get("strategy"),
                "related_files": list(related_files),
                "memory_block": memory_block,
                "trend_block": trend_block,
                "repo_block": repo_block,
                "retry_hint": retry_hint
            }

            if not any([memory_block, trend_block, repo_block]):
                log_info(f"[CONTEXT_BUILDER] Minimal context → {file_path}")

            log_info(f"[CONTEXT_BUILDER] File context built → {file_path}")
            return final_context

        except Exception as e:
            log_error(f"[CONTEXT_BUILDER] File context failed → {e}")
            return {}

    def build_prompt_context(self, file_context, max_chars=6000):
        try:
            if not isinstance(file_context, dict):
                return ""

            blocks = []

            core_info = f"""
PROJECT: {file_context.get("project_name")}
FILE: {file_context.get("file")}
STRATEGY: {file_context.get("strategy")}
""".strip()

            blocks.append(core_info)

            if file_context.get("retry_hint"):
                blocks.append(f"RETRY FIXES:\n{file_context.get('retry_hint')}")

            if file_context.get("memory_block"):
                blocks.append(file_context["memory_block"])

            if file_context.get("trend_block"):
                blocks.append(file_context["trend_block"])

            if file_context.get("repo_block"):
                blocks.append(file_context["repo_block"])

            if file_context.get("related_files"):
                related = "\n".join(
                    f"- {f}" for f in file_context["related_files"][:10]
                    if isinstance(f, str)
                )
                if related:
                    blocks.append(f"RELATED FILES:\n{related}")

            combined = "\n\n".join(blocks).strip()

            if len(combined) > max_chars:
                combined = combined[:max_chars]
                log_info("[CONTEXT_BUILDER] Prompt truncated")

            return combined

        except Exception as e:
            log_error(f"[CONTEXT_BUILDER] Prompt context failed → {e}")
            return ""
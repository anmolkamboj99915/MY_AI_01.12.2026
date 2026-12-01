from core.functions.logging.logger import log_info, log_error


class PlannerContextAdapter:
    """
    Adapts Planner output → CodeGenerator usable context
    """

    def __init__(self):
        pass

    def _safe_list(self, value):
        return value if isinstance(value, list) else []

    def _safe_dict(self, value):
        return value if isinstance(value, dict) else {}

    def _extract_paths(self, items):
        paths = set()

        if not isinstance(items, (list, tuple, set)):
            return []

        for item in items:
            if isinstance(item, dict):
                path = item.get("path")
            else:
                path = item

            if isinstance(path, str):
                # ✅ FIX 1: proper normalization
                clean = str(path).replace("\\", "/").strip().lower()
                while "\n" in clean:
                    clean = clean.replace("\n", " ").strip()
                clean = clean.lstrip("./")
                while "//" in clean:
                    clean = clean.replace("//", "/")
                if clean:
                    paths.add(clean)

        return list(paths)

    def adapt(self, plan):
        if not isinstance(plan, dict):
            log_error(f"[PLANNER_ADAPTER] Invalid plan input → {type(plan)}")
            return {
                "project_name": "unknown_project",
                "files": [],
                "folders": [],
                "features": [],
                "strategy": "",
                "trending_features": [],
                "similar_projects": [],
                "raw_plan": {}
            }

        try:
            project_name = str(plan.get("project_name") or "").strip()
            if not project_name:
                project_name = "unnamed_project"

            files = self._safe_list(plan.get("files"))
            folders = self._safe_list(plan.get("folders"))
            metadata = self._safe_dict(plan.get("metadata"))

            # ✅ FIX 2: safer feature normalization
            raw_features = metadata.get("features") if isinstance(metadata, dict) else []
            if not isinstance(raw_features, (list, tuple, set)):
                raw_features = []

            features = []
            seen = set()

            for f in raw_features:
                if isinstance(f, str):
                    clean = f.lower().strip()
                    if clean and clean not in seen:
                        seen.add(clean)
                        features.append(clean)

            strategy = str(metadata.get("strategy") or "").strip()
            trending = self._safe_list(metadata.get("trending_features"))
            similar_projects = self._safe_list(metadata.get("similar_projects"))

            file_paths = self._extract_paths(files)
            folder_paths = self._extract_paths(folders)

            context = {
                "project_name": project_name,
                "files": file_paths,
                "folders": folder_paths,
                "features": features,
                "strategy": strategy,
                "trending_features": trending,
                "similar_projects": similar_projects,
                "raw_plan": plan
            }

            log_info(f"[PLANNER_ADAPTER] Context built → {project_name}")
            return context

        except Exception as e:
            log_error(f"[PLANNER_ADAPTER] Adapt failed → {e}")
            return {
                "project_name": "error_project",
                "files": [],
                "folders": [],
                "features": [],
                "strategy": "",
                "trending_features": [],
                "similar_projects": [],
                "raw_plan": plan if isinstance(plan, dict) else {}
            }

    def get_file_context(self, context, file_path):
        try:
            if not isinstance(context, dict):
                return {}

            # ✅ FIX 3: normalize path
            if not isinstance(file_path, str):
                return {}

            file_path = str(file_path).replace("\\", "/").strip().lower()
            while "\n" in file_path:
                file_path = file_path.replace("\n", " ").strip()
            file_path = file_path.lstrip("./")
            while "//" in file_path:
                file_path = file_path.replace("//", "/")
            file_name = file_path.split("/")[-1].split(".")[0].lower()

            related_files = []

            # ✅ FIX 4: safe list
            files = context.get("files", [])
            if not isinstance(files, list):
                files = []
                
            base_a = file_name.split("_")[0] if "_" in file_name else file_name
            for f in files:
                if not isinstance(f, str):
                    continue

                f = f.replace("\\", "/").strip()
                while "\n" in f:
                    f = f.replace("\n", " ").strip()
                f = f.lstrip("./")
                other_name = f.split("/")[-1].split(".")[0].lower()

                if not other_name:
                    continue

                base_b = other_name.split("_")[0]
                if f != file_path:
                    
                    if (
                        file_name == other_name
                        or base_a == base_b
                        or file_name.startswith(other_name)
                        or other_name.startswith(file_name)
                    ):
                        related_files.append(f)
            related_files = list(dict.fromkeys(related_files))
            return {
                "file": file_path,
                "project_name": context.get("project_name"),
                "features": context.get("features") if isinstance(context.get("features"), list) else [],
                "strategy": context.get("strategy"),
                "related_files": related_files[:10],
                "trending_features": context.get("trending_features") if isinstance(context.get("trending_features"), list) else [],
                "similar_projects": context.get("similar_projects") if isinstance(context.get("similar_projects"), list) else [],
            }

        except Exception as e:
            log_error(f"[PLANNER_ADAPTER] File context failed → {e}")
            return {}
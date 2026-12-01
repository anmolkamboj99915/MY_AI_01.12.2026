from core.functions.logging.logger import log_info, log_error


class DependencyGraph:
    """
    Dependency Graph for CodeGenerator (v2)
    """

    def __init__(self):
        self._cache = {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _normalize(self, path):
        if not isinstance(path, str):
            return ""
        return path.replace("\\", "/").strip()

    def _extract_name(self, path):
        try:
            name = path.split("/")[-1]
            return name.rsplit(".", 1)[0]
        except Exception:
            return ""

    def build(self, files):
        try:
            files = self._safe_list(files)

            # ✅ FIX 1: normalized + filtered cache key
            normalized_files = [
                self._normalize(f)
                for f in files
                if isinstance(f, str) and self._normalize(f)
            ]

            cache_key = tuple(sorted(normalized_files))

            if cache_key in self._cache:
                return self._cache[cache_key]

            graph = {}
            name_map = {}

            # ✅ FIX 2: use normalized list consistently
            for norm in normalized_files:
                name = self._extract_name(norm)

                if not norm or not name:
                    continue

                graph[norm] = []
                name_map.setdefault(name, []).append(norm)

            for f in graph.keys():
                fname = self._extract_name(f).lower()

                for other_name, paths in name_map.items():
                    for other_path in paths:
                        if other_path == f:
                            continue

                        other_lower = other_name.lower()

                        # ✅ FIX 3: improved matching
                        if (
                            fname == other_lower
                            or fname.startswith(other_lower + "_")
                            or other_lower in fname
                        ):
                            if other_path not in graph[f]:
                                graph[f].append(other_path)

                        # pattern rules
                        if "routes" in fname and "model" in other_lower:
                            if other_path not in graph[f]:
                                graph[f].append(other_path)

                        if "service" in fname and "model" in other_lower:
                            if other_path not in graph[f]:
                                graph[f].append(other_path)

                        if "controller" in fname and (
                            "service" in other_lower or "model" in other_lower
                        ):
                            if other_path not in graph[f]:
                                graph[f].append(other_path)

            # deduplicate (still keep as safety)
            for k in graph:
                seen = set()
                unique = []
                for dep in graph[k]:
                    if dep not in seen:
                        seen.add(dep)
                        unique.append(dep)
                graph[k] = unique

            self._cache[cache_key] = graph

            log_info(f"[DEPENDENCY_GRAPH] Built → {len(graph)} nodes")
            return graph

        except Exception as e:
            log_error(f"[DEPENDENCY_GRAPH] Build failed → {e}")
            return {}

    def get_order(self, graph):
        try:
            if not isinstance(graph, dict):
                return []

            visited = set()
            temp = set()
            result = []
            has_cycle = False

            def visit(node):
                nonlocal has_cycle

                if node in visited:
                    return
                if node in temp:
                    has_cycle = True
                    return

                temp.add(node)

                # ✅ FIX 4: safe traversal
                for dep in graph.get(node, []):
                    if dep in graph:
                        visit(dep)

                temp.remove(node)
                visited.add(node)
                result.append(node)

            for node in graph:
                visit(node)

            if has_cycle:
                log_error("[DEPENDENCY_GRAPH] Cycle detected → falling back to original order")
                return list(graph.keys())
            return result

        except Exception as e:
            log_error(f"[DEPENDENCY_GRAPH] Order failed → {e}")
            return list(graph.keys()) if isinstance(graph, dict) else []

    def get_dependencies(self, graph, file_path):
        try:
            file_path = self._normalize(file_path)

            if not isinstance(graph, dict):
                return []

            deps = graph.get(file_path, [])
            return deps[:10] if isinstance(deps, list) else []

        except Exception as e:
            log_error(f"[DEPENDENCY_GRAPH] Dependency fetch failed → {e}")
            return []
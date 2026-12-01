import os


class DependencyGraph:
    """
    Builds a lightweight dependency graph across project files.
    """

    MAX_FILES = 100

    def build(self, project_path):

        if not project_path or not isinstance(project_path, str):
            return {}

        graph = {}

        try:
            count = 0

            for root, _, files in os.walk(project_path):

                for f in files:
                    if count >= self.MAX_FILES:
                        break

                    if not f.endswith(".py"):
                        continue

                    # 🔥 FIX 1 — moved inside loop (correct scope)
                    full_path = os.path.join(root, f)

                    try:
                        with open(full_path, "r", encoding="utf-8", errors="ignore") as file:
                            code = file.read(100000)
                    except Exception:
                        continue

                    rel_path = self._rel(project_path, full_path)
                    imports = self._extract_imports(code)

                    graph[rel_path] = imports

                    count += 1

                if count >= self.MAX_FILES:
                    break

        except Exception:
            return {}

        return graph

    def get_dependents(self, graph, target_file):

        if not isinstance(graph, dict):
            return []

        result = []

        target_name = self._module_name(target_file)
        target_name_alt = target_file.replace("\\", "/").split("/")[-1].replace(".py", "")

        for file, deps in graph.items():

            for dep in deps:
                # 🔥 FIX 2 — relaxed matching (handles nested imports)
                if (
                    dep == target_name
                    or dep == target_name_alt
                    or target_name in dep
                ):
                    result.append(file)
                    break

        return result

    def _extract_imports(self, code):

        imports = set()
        ignore = {"os", "sys", "time", "json", "re"}

        if not isinstance(code, str):
            return []

        for line in code.splitlines():
            line = line.strip()

            if line.startswith("import "):
                parts = line.replace(",", " ").split()
                i = 1
                while i < len(parts):
                    p = parts[i]

                    if p == "as":
                        i += 2
                        continue

                    imports.add(p.split(".")[0])
                    i += 1

            elif line.startswith("from "):
                parts = line.split()
                if len(parts) >= 2:
                    module = parts[1]
                    if module.startswith("."):
                        continue

                    module = module.split(".")[0]
                    if module not in ignore:
                        imports.add(module)

        return [i.strip() for i in imports if isinstance(i, str) and i.strip()]

    def _module_name(self, file_path):
        try:
            name = os.path.basename(file_path)
            if name.endswith(".py"):
                name = name[:-3]
            return name
        except Exception:
            return ""

    def _rel(self, project_path, full_path):
        try:
            return os.path.relpath(full_path, project_path).replace("\\", "/")
        except Exception:
            return full_path
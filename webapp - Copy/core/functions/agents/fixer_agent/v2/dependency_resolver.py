import os


class DependencyResolver:
    """
    Handles multi-file awareness for dependency-related fixes.

    Responsibilities:
    - find related files in project
    - detect potential dependency links (basic level)
    """

    MAX_FILES = 20

    def find_related_files(self, project_path, target_file):
        """
        Returns nearby python files (same module / project)
        """

        if not project_path or not target_file:
            return []

        related = []

        try:
            target_dir = os.path.dirname(os.path.abspath(
                os.path.join(project_path, target_file)
            ))

            for root, _, files in os.walk(project_path):

                for f in files:
                    if not f.endswith(".py"):
                        continue

                    full_path = os.path.join(root, f)

                    # skip same file
                    if full_path.endswith(target_file):
                        continue

                    # prioritize same directory
                    if root == target_dir:
                        related.insert(0, full_path)
                    else:
                        related.append(full_path)

                    if len(related) >= self.MAX_FILES:
                        return related

        except Exception:
            return []

        return related

    def detect_import_dependency(self, code, filename):
        """
        Basic detection:
        checks if filename appears in import statements
        """

        if not isinstance(code, str) or not filename:
            return False

        filename = filename.replace(".py", "")

        lines = code.splitlines()

        for line in lines:
            line = line.strip()

            if line.startswith("import ") or line.startswith("from "):
                if filename in line:
                    return True

        return False
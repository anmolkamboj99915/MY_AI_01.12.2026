import json
import os


def _default_memory():
    return {
        "stdlib": [],
        "external": [],
        "internal": {},
        "project_root_name": None
    }


def load_memory(memory_file):
    if not isinstance(memory_file, str) or not memory_file:
        return _default_memory()

    if os.path.exists(memory_file):
        try:
            with open(memory_file, "r", encoding="utf-8") as f:
                data = json.load(f)

                if not isinstance(data, dict):
                    return _default_memory()

                if not isinstance(data.get("internal"), dict):
                    data["internal"] = {}

                if not isinstance(data.get("stdlib"), list):
                    data["stdlib"] = []

                if not isinstance(data.get("external"), list):
                    data["external"] = []

                if "project_root_name" not in data:
                    data["project_root_name"] = None

                external = data.get("external")
                if isinstance(external, list):
                    data["external"] = [
                        x for x in external
                        if not (isinstance(x, str) and x.startswith("core_modules"))
                    ]

                root = data.get("project_root_name")
                if not isinstance(root, str) or not root.strip():
                    data["project_root_name"] = "core_modules"
                else:
                    data["project_root_name"] = root.strip().lower()

                return data

        except Exception:
            return _default_memory()

    return _default_memory()


def save_memory(memory_file, memory):
    if not isinstance(memory, dict):
        raise TypeError("memory must be a dict")

    if not isinstance(memory_file, str) or not memory_file:
        raise TypeError("memory_file must be a non-empty string")

    dir_path = os.path.dirname(memory_file)
    if dir_path:
        os.makedirs(dir_path, exist_ok=True)

    temp_file = memory_file + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2)

    os.replace(temp_file, memory_file)


def update_memory(memory, module):
    if not isinstance(memory, dict):
        raise TypeError("memory must be a dict")

    if not isinstance(module, str) or not module.strip():
        raise ValueError("module must be a non-empty string")

    module = module.strip().lower()
    root = module.split(".")[0]

    if not isinstance(memory.get("internal"), dict):
        memory["internal"] = {}

    if not isinstance(memory.get("stdlib"), list):
        memory["stdlib"] = []

    if not isinstance(memory.get("external"), list):
        memory["external"] = []

    if module in memory["internal"]:
        current = memory["internal"].get(module, 0)
        if not isinstance(current, int):
            current = 0
        memory["internal"][module] = current + 1
        return

    if root in (
        "os", "sys", "json", "re", "time", "math",
        "random", "datetime", "typing", "subprocess",
        "pathlib", "collections"
    ):
        if root not in memory["stdlib"]:
            memory["stdlib"].append(root)
        return

    memory["internal"][module] = 1
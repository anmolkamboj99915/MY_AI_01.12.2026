from collections import defaultdict

_graph = defaultdict(set)


def add_relation(a, b):
    if not isinstance(a, str) or not isinstance(b, str):
        return

    a = a.strip().lower()
    b = b.strip().lower()

    if not a or not b:
        return

    _graph[a].add(b)
    _graph[b].add(a)


def build_from_project(project):
    if not isinstance(project, dict):
        return

    name = project.get("project_name")
    features = project.get("features", [])

    if not isinstance(name, str) or not name.strip():
        return

    if not isinstance(features, (list, tuple, set)):
        features = []

    for f in features:
        add_relation(name, f)


def get_related(node):
    if not isinstance(node, str):
        return []

    node = node.strip().lower()
    return sorted(_graph.get(node, []))
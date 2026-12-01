import ast


def _extract_base_name(node):
    """
    Extract base identifier from nested attributes.
    Example:
        a.b.c -> returns 'a'
    """
    while isinstance(node, ast.Attribute):
        node = node.value

    if isinstance(node, ast.Name) and isinstance(node.id, str):
        return node.id

    return None


def pass2_usage(tree):
    # =========================
    # INPUT SAFETY
    # =========================
    if not isinstance(tree, ast.AST):
        return set()

    used_names = set()

    # =========================
    # MAIN WALK
    # =========================
    for node in ast.walk(tree):

        # =========================
        # DIRECT NAMES
        # =========================
        if isinstance(node, ast.Name):
            name = getattr(node, "id", None)
            if isinstance(name, str) and name:
                used_names.add(name)

        # =========================
        # ATTRIBUTE CHAINS
        # =========================
        elif isinstance(node, ast.Attribute):
            base = _extract_base_name(node)
            if isinstance(base, str) and base:
                used_names.add(base)

        # =========================
        # IMPORT ALIAS USAGE (edge)
        # =========================
        elif isinstance(node, ast.alias):
            asname = getattr(node, "asname", None)
            if isinstance(asname, str) and asname:
                used_names.add(asname)

    return used_names
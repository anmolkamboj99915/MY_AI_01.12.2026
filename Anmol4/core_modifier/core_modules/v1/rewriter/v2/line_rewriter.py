def rewrite_line(line, original, resolved, imp_type):
    if not isinstance(line, str):
        raise TypeError("line must be a string")

    if not isinstance(original, str) or not isinstance(resolved, str):
        raise TypeError("original and resolved must be strings")

    if imp_type not in ("import", "from"):
        return line

    original = original.strip()
    resolved = resolved.strip()

    if not original or not resolved:
        return line

    newline = "\n" if line.endswith("\n") else ""

    code_part, sep, comment_tail = line.partition("#")
    comment_part = f"#{comment_tail}" if sep else ""

    leading_spaces = code_part[:len(code_part) - len(code_part.lstrip())]
    stripped = code_part.strip()

    if "import " not in stripped:
        return line

    if imp_type == "import" and stripped.startswith("import "):

        parts = stripped[len("import "):].split(",")
        new_parts = []

        for part in parts:
            part = part.strip()

            if " as " in part:
                name, alias = part.split(" as ", 1)
                name = name.strip()
                alias = alias.strip()

                if name == original or name.startswith(original + "."):
                    name = name.replace(original, resolved, 1)
                    new_parts.append(f"{name} as {alias}")
                else:
                    new_parts.append(part)
            else:
                if part == original or part.startswith(original + "."):
                    part = part.replace(original, resolved, 1)
                    new_parts.append(part)
                else:
                    new_parts.append(part)

        return f"{leading_spaces}import {', '.join(new_parts)}{comment_part}{newline}"

    if imp_type == "from" and stripped.startswith("from "):

        if " import " not in stripped:
            return line

        left, right = stripped.split(" import ", 1)
        module = left[len("from "):].strip()

        if not (module == original or module.startswith(original + ".")):
            return line

        module = module.replace(original, resolved, 1)
        new_line = f"from {module} import {right.strip()}"

        return f"{leading_spaces}{new_line}{comment_part}{newline}"

    return line
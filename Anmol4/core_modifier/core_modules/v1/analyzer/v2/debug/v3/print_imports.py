def print_imports(data):
    # =========================
    # SAFE DATA ACCESS
    # =========================
    if not isinstance(data, dict):
        print("  Imports: []")
        return

    imports = data.get("imports")

    if not isinstance(imports, (list, tuple)):
        print("  Imports: []")
        return

    safe_modules = sorted(
        {
            imp.get("module")
            for imp in imports
            if isinstance(imp, dict) and isinstance(imp.get("module"), str) and imp.get("module")
        }
    )

    print(f"  Imports: {safe_modules}")
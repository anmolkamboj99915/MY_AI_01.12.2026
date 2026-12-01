def print_module_header(module):
    # =========================
    # SAFE MODULE FORMAT
    # =========================
    if not isinstance(module, str):
        module = str(module) if module is not None else ""

    module = module.strip()

    if not module:
        print("📄 <unknown>")
        return

    print(f"📄 {module}")
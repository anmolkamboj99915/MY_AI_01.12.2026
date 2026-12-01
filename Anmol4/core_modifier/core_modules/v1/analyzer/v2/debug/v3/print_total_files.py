def print_total_files(analysis):
    # =========================
    # SAFE LENGTH ACCESS
    # =========================
    if not isinstance(analysis, dict):
        print("Total files analyzed: 0\n")
        return

    # count only valid entries
    count = sum(
        1 for v in analysis.values()
        if isinstance(v, dict)
    )

    print(f"Total files analyzed: {count}\n")
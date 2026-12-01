class DebuggerBridge:
    """
    Converts Debugger output → Fixer input format
    """

    def transform(self, debugger_output):
        """
        :param debugger_output: dict from DebuggerAgent
        :return: dict formatted for FixerAgent
        """

        if not isinstance(debugger_output, dict):
            return {"diagnoses": []}

        diagnoses = debugger_output.get("diagnoses", [])

        if not isinstance(diagnoses, list):
            return {"diagnoses": []}

        transformed = []

        for item in diagnoses:
            if not isinstance(item, dict):
                continue

            file_path = item.get("file")

            if not file_path or not isinstance(file_path, str):
                continue

            # ---------------- EXTRACT FIXES ----------------
            fixes = []

            # common debugger outputs
            if isinstance(item.get("fixes"), list):
                fixes.extend(item["fixes"])

            if isinstance(item.get("suggestions"), list):
                fixes.extend(item["suggestions"])

            if isinstance(item.get("patches"), list):
                fixes.extend(item["patches"])

            # fallback single fix
            single_fix = item.get("fix")
            if single_fix:
                fixes.append(single_fix)

            # deduplicate raw fixes
            unique_fixes = []
            seen = set()

            for f in fixes:
                # 🔒 allow only valid fix types
                if not isinstance(f, (dict, str)):
                    continue

                key = str(f)
                if key not in seen:
                    seen.add(key)
                    unique_fixes.append(f)

            # 🔒 skip empty fixes (prevents useless pipeline runs)
            if not unique_fixes:
                continue

            transformed.append({
                "file": file_path,
                "fixes": unique_fixes,
                "errors": item.get("errors") or item.get("error") or ""
            })

        return {"diagnoses": transformed}
class SymbolTable:
    """
    Tracks symbols across project files.
    """

    MAX_FILES = 100

    def build(self, file_map):

        if not isinstance(file_map, dict):
            return {}

        table = {}
        count = 0

        try:
            for file_path, code in list(file_map.items()):
                if count >= self.MAX_FILES:
                    break

                if not isinstance(code, str):
                    continue

                symbols = self._extract_symbols(code)

                for sym in symbols:
                    norm = self._normalize(sym)

                    # 🔥 FIX 1 — store PRIMARY location only (stable contract)
                    if norm not in table:
                        table[norm] = file_path

                count += 1

        except Exception:
            return {}

        return table

    def find(self, symbol, table):

        if not symbol or not isinstance(table, dict):
            return []

        norm = self._normalize(symbol)

        file = table.get(norm)
        return [file] if file else []

    def _extract_symbols(self, code):

        symbols = set()
        MAX_SYMBOLS = 1000

        try:
            lines = code.splitlines()

            for i, line in enumerate(lines):
                line = line.strip()

                # ---------------- FUNCTIONS ----------------
                if line.startswith("def "):
                    name = line.split("def ", 1)[1]
                    name = name.split("(", 1)[0].strip()
                    if name and len(symbols) < MAX_SYMBOLS:
                        symbols.add(name)

                # ---------------- CLASSES ----------------
                elif line.startswith("class "):
                    name = line.split("class ", 1)[1]
                    name = name.split("(", 1)[0]
                    name = name.split(":", 1)[0].strip()
                    if name and len(symbols) < MAX_SYMBOLS:
                        symbols.add(name)

                # ---------------- SAFE VARIABLE EXTRACTION ----------------
                elif (
                    "=" in line
                    and not line.startswith(("if ", "while ", "for ", "return ", "#"))
                    and all(op not in line for op in ["==", "!=", ">=", "<=", "+=", "-=", "*=", "/="])
                ):
                    # 🔥 FIX 2 — only allow top-level assignments (indent = 0)
                    if line.startswith((" ", "\t")):
                        continue

                    left = line.split("=", 1)[0].strip()

                    if left.isidentifier():
                        symbols.add(left)

                    elif "," in left:
                        for item in left.split(","):
                            item = item.strip()
                            if item.isidentifier():
                                symbols.add(item)

        except Exception:
            return set()

        return symbols

    def _normalize(self, name):
        """
        🔥 FIX 3 — normalize symbols for consistency
        """
        try:
            return str(name).strip().lower()
        except Exception:
            return str(name)
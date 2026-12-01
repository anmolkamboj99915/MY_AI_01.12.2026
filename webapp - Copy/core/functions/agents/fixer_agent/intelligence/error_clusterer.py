class ErrorClusterer:
    """
    Groups similar errors into clusters.

    Purpose:
    - detect repeated root issues
    - enable single-fix → multi-file impact
    - reduce redundant fixing
    """

    def cluster(self, diagnoses):
        """
        :param diagnoses: list of diagnosis dicts
        :return: dict {cluster_key: [items]}
        """
        if not isinstance(diagnoses, list):
            return {}

        clusters = {}

        for item in diagnoses:
            if not isinstance(item, dict):
                continue

            error = str(item.get("errors") or "").lower().strip()

            # 🔥 FIX: cluster ONLY by error type (NOT file)
            key = self._normalize(error)

            if key not in clusters:
                clusters[key] = []

            clusters[key].append(item)

        return clusters

    def _normalize(self, error):
        """
        Convert raw error → cluster key
        """
        if not isinstance(error, str):
            return "unknown"

        error = error.lower().strip()
        base = error.split(":")[0].strip()

        if (
            "importerror" in base
            or "modulenotfounderror" in base
            or "module not found" in error
        ):
            return "import_error"

        if "nameerror" in base or "not defined" in error or "undefined" in error:
            return "undefined_error"

        if "syntaxerror" in base or "indentationerror" in base or "syntax" in error:
            return "syntax_error"

        if "typeerror" in base or "type error" in error:
            return "type_error"

        if "attributeerror" in base or "has no attribute" in error:
            return "attribute_error"

        if "valueerror" in base:
            return "value_error"

        if "keyerror" in base:
            return "key_error"

        if "indexerror" in base:
            return "index_error"

        if "zerodivisionerror" in base:
            return "zero_division"

        return "generic_error" if error else "unknown"
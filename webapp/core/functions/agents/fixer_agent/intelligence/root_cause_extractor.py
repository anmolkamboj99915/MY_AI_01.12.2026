class RootCauseExtractor:

    def extract(self, error_context):

        if not isinstance(error_context, str):
            return self._unknown()

        error = str(error_context or "").lower().strip()
        base_error = error.split(":")[0].strip()

        try:
            if "module not found" in error or "no module named" in error or "modulenotfounderror" in base_error:
                return {"type": "missing_dependency", "details": error_context}

            if "not defined" in error or "undefined" in error or "nameerror" in base_error:
                return {"type": "undefined_symbol", "details": error_context}

            if "importerror" in base_error or "cannot import" in error:
                return {"type": "import_error", "details": error_context}

            if "syntaxerror" in base_error or "indentationerror" in base_error or "syntax" in error:
                return {"type": "syntax_error", "details": error_context}

            if "typeerror" in base_error or "type error" in error:
                return {"type": "type_mismatch", "details": error_context}

            if "attributeerror" in base_error or "has no attribute" in error:
                return {"type": "attribute_error", "details": error_context}

            if "valueerror" in base_error:
                return {"type": "value_error", "details": error_context}

            if "keyerror" in base_error:
                return {"type": "key_error", "details": error_context}

            if "indexerror" in base_error:
                return {"type": "index_error", "details": error_context}

            if "zerodivisionerror" in base_error:
                return {"type": "zero_division", "details": error_context}

            if (
                "timeout" in error
                or "runtimeerror" in base_error
                or "traceback" in error
                or "exception" in error
            ):
                return {"type": "runtime_failure", "details": error_context}

            if "assert" in error or "test" in error:
                return {"type": "test_failure", "details": error_context}

            return self._generic(error_context)

        except Exception:
            return self._unknown()

    def _generic(self, error_context):
        return {"type": "generic_error", "details": error_context}

    def _unknown(self):
        return {"type": "unknown", "details": ""}
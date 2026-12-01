# === FUNCTIONS INJECTOR ===

class ImportInjector:
    def __init__(self, all_modules, module_to_feature=None):
        if not isinstance(all_modules, (set, list, tuple)):
            raise TypeError("all_modules must be a set, list, or tuple")

        validated_modules = set()
        for m in all_modules:
            if not isinstance(m, str):
                raise TypeError("all_modules must contain only strings")
            m = m.strip()
            if not m:
                raise ValueError("all_modules cannot contain empty strings")
            validated_modules.add(m)

        self.all_modules = validated_modules

        self.project_roots = {
            m.split(".")[0]
            for m in self.all_modules
            if isinstance(m, str) and m
        }

        if module_to_feature is None:
            self.module_to_feature = {}
        elif not isinstance(module_to_feature, dict):
            raise TypeError("module_to_feature must be a dict")
        else:
            validated_map = {}
            for k, v in module_to_feature.items():
                if not isinstance(k, str):
                    raise TypeError("module_to_feature keys must be strings")
                k = k.strip()
                if not k:
                    continue
                if v is not None and not isinstance(v, str):
                    raise TypeError("module_to_feature values must be strings or None")
                validated_map[k] = v.strip() if isinstance(v, str) else None
            self.module_to_feature = validated_map

        self.features = {
            f for f in self.module_to_feature.values()
            if isinstance(f, str) and f
        }

    # ==========================================================
    def _validate_module(self, module):
        if not isinstance(module, str) or not module.strip():
            raise ValueError("module must be a non-empty string")

        module = module.strip()
        parts = module.split(".")

        if any(not isinstance(p, str) or not p.strip() for p in parts):
            raise ValueError("module contains empty segments")

        return [p.strip() for p in parts]

    def _is_valid_feature_pair(self, original, injected):
        original = original.strip()
        injected = injected.strip()

        original_feature = self.module_to_feature.get(original)
        injected_feature = self.module_to_feature.get(injected)

        if injected_feature is not None and not isinstance(injected_feature, str):
            raise TypeError("module_to_feature values must be strings")

        if original_feature is not None and not isinstance(original_feature, str):
            raise TypeError("module_to_feature values must be strings")

        if injected_feature and not original_feature:
            return False

        if original_feature and injected_feature and original_feature != injected_feature:
            return False

        return True

    # ==========================================================
    # MAIN INJECT METHOD
    # ==========================================================
    def inject(self, module):
        parts = self._validate_module(module)

        root = parts[0]

        if root not in self.project_roots:
            return None

        if len(parts) == 1 or len(parts) > 2:
            return None

        suffix = parts[1:]

        candidates = []

        for feature in self.features:
            if not isinstance(feature, str) or not feature:
                continue

            injected = ".".join([root, feature] + suffix)

            if injected in self.all_modules:
                if self._is_valid_feature_pair(module, injected):
                    candidates.append(injected)

        if len(candidates) != 1:
            return None

        return candidates[0]

    # ==========================================================
    # OPTIONAL: CHECK IF INJECTION POSSIBLE
    # ==========================================================
    def can_inject(self, module):
        try:
            parts = self._validate_module(module)
        except Exception:
            return False

        root = parts[0]

        if root not in self.project_roots:
            return False

        if len(parts) == 1 or len(parts) > 2:
            return False

        suffix = parts[1:]

        for feature in self.features:
            if not isinstance(feature, str) or not feature:
                continue

            injected = ".".join([root, feature] + suffix)

            if injected in self.all_modules:
                if self._is_valid_feature_pair(module, injected):
                    return True

        return False
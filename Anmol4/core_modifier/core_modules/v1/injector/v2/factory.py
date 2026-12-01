from .injector_class import ImportInjector


def create_injector(index_data):
    if not isinstance(index_data, dict):
        raise TypeError("index_data must be a dict")

    all_modules = index_data.get("all_modules")
    if not isinstance(all_modules, (set, list, tuple)):
        raise ValueError("index_data['all_modules'] must be a set, list, or tuple")

    # ✅ FIX: sanitize instead of rejecting partially invalid collections
    safe_modules = {
        m.strip()
        for m in all_modules
        if isinstance(m, str) and m.strip()
    }

    if not safe_modules:
        return None

    module_to_feature = index_data.get("module_to_feature")
    if module_to_feature is None:
        module_to_feature = {}
    elif not isinstance(module_to_feature, dict):
        raise ValueError("index_data['module_to_feature'] must be a dict")

    # ✅ FIX: sanitize feature map to avoid injector hard failures
    safe_feature_map = {}
    for k, v in module_to_feature.items():
        if not isinstance(k, str) or not k.strip():
            continue
        if v is not None and not isinstance(v, str):
            continue
        safe_feature_map[k.strip()] = v.strip() if isinstance(v, str) else None

    return ImportInjector(safe_modules, safe_feature_map)
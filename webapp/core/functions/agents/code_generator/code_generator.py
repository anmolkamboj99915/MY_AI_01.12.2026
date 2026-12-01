__all__ = ["CodeGenerator"]

try:
    from .v7 import CodeGenerator
except ImportError as e_v7:
    try:
        from .v6 import CodeGenerator
    except ImportError as e_v6:
        try:
            from .v5 import CodeGenerator
        except ImportError as e_v5:
            try:
                from .v4 import CodeGenerator
            except ImportError as e_v4:
                try:
                    from .v3 import CodeGenerator
                except ImportError as e_v3:
                    try:
                        from .v2 import CodeGenerator
                    except ImportError as e_v2:
                        try:
                            from .v1 import CodeGenerator
                        except ImportError as e_v1:
                            raise ImportError(
                                f"Failed to import CodeGenerator → "
                                f"v7: {e_v7} | v6: {e_v6} | v5: {e_v5} | "
                                f"v4: {e_v4} | v3: {e_v3} | v2: {e_v2} | v1: {e_v1}"
                            )
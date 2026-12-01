try:
    # Check full v3 readiness
    from core.functions.agents.debugger_agent import integration as _int_check
    from core.functions.agents.debugger_agent import memory as _mem_check
    from core.functions.agents.debugger_agent import v3 as _v3_check

    _ = (_v3_check, _mem_check, _int_check)

    from .debugger_controller import DebuggerAgent

except Exception:
    try:
        # Fallback to v2
        from core.functions.agents.debugger_agent import v2 as _v2_check

        _ = _v2_check

        from .debugger_controller import DebuggerAgent

    except Exception:
        from .stages.v1 import DebuggerAgent


__all__ = ["DebuggerAgent"]
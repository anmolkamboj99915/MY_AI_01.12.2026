from .v1 import FixerAgent as LegacyFixerAgent
from .v3 import build_fixer_v3
from .utils.file_handler import make_file_loader, make_file_writer


class FixerAgent:
    """
    Unified Fixer Agent (v1 + v3)

    - v3 runs by default (safe)
    - fallback to legacy on failure
    """

    def __init__(self, *args, **kwargs):
        # 🔹 provide safe default LLM
        class _DummyLLM:
            def generate(self, prompt):
                return None

        # 🔹 legacy (existing system)
        self.legacy = LegacyFixerAgent(
            llm=kwargs.get("llm") or _DummyLLM()
        )

        # 🔹 build v3 system
        self.v3, self.components = build_fixer_v3(
            legacy_fixer=self.legacy,
            enabled=True
        )

    def fix(
        self,
        project_path,
        diagnoses,
        file_loader=None,
        file_writer=None,
        project_context=None,
        request_id=None
    ):
        """
        Entry point (same signature + extended support)
        """

        resolved_loader = file_loader or make_file_loader(project_path)
        resolved_writer = file_writer or make_file_writer(project_path, request_id=request_id)

        if not callable(resolved_loader):
            raise RuntimeError("FixerAgent: file_loader could not be configured")

        if not callable(resolved_writer):
            raise RuntimeError("FixerAgent: file_writer could not be configured")
        
        # 🔒 normalize diagnoses early (shared for v3 + legacy)
        if isinstance(diagnoses, dict):
            diagnoses = diagnoses.get("diagnoses", [])

        if not isinstance(diagnoses, list):
            diagnoses = []

        return self.v3.fix(
            project_path=project_path,
            diagnoses=diagnoses,
            file_loader=resolved_loader,
            file_writer=resolved_writer,
            components=self.components,
            request_id=request_id
        )
        

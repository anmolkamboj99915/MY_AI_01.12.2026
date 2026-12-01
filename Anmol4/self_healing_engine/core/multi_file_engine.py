import os
from core.engine import SelfHealingEngine
from core.loop_controller import LoopController
from ai.llm_router import LLMRouter
from core.logger import log_error, log_info
from config.settings import Settings
from core.dependency_graph import DependencyGraph
from memory.project_memory import ProjectMemory
from core.cross_file_manager import CrossFileManager

import hashlib



class MultiFileEngine:
    def __init__(self, root_dir):
        self.root = root_dir
        self.router = LLMRouter()
        self.dep_graph = DependencyGraph()
        self.project_memory = ProjectMemory()
        self.cross_file = CrossFileManager()
        
        
    def process(self):
        paths = self._collect_files()

        for path in paths:
            self._process_file(path)

    def _collect_files(self) -> list:
        paths = []

        for root, _, files in os.walk(self.root):
            for file in files:
                if file.endswith(".py"):
                    paths.append(os.path.join(root, file))

        return paths
    
    
    def _hash(self, code: str) -> str:
        try:
            return hashlib.md5(code.encode("utf-8")).hexdigest()
        except Exception:
            return ""
    
    def _process_file(self, path: str):
        try:
            log_info(f"[MULTI_FILE] Processing: {path}")

            with open(path, "r", encoding="utf-8") as f:
                code = f.read()

            # 🧠 dependency extraction
            dependencies = self.dep_graph.build(path, code)

            # 🧠 register in global graph
            self.dep_graph.update(path, dependencies)

            # 🧠 change detection
            code_hash = self._hash(code)

            if not self.project_memory.is_changed(path, code_hash):
                log_info(f"[MULTI_FILE] Skipping unchanged file: {path}")
                return

            engine = SelfHealingEngine(code, self.router)

            # ✅ Fresh loop per file (prevents hidden state leakage)
            loop = LoopController(max_iterations=Settings.MAX_ITERATIONS)

            fixed = loop.run(engine)

            # ✅ Write only if meaningful change
            if (
                fixed
                and isinstance(fixed, str)
                and fixed.strip()
                and fixed.strip() != code.strip()
            ):
                # 🧠 prepare file map (current file only for now)
                file_map = {path: fixed}

                # 🧠 future-safe propagation hook (no change if no rename)
                # file_map = self.cross_file.propagate(file_map, {
                #     "type": "noop"
                # })

                updated_code = file_map.get(path, fixed)

                from main import _build_output_path

                output_path = _build_output_path(path)

                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(updated_code)

                self.project_memory.save(
                    path,
                    issues=[],
                    dependencies=dependencies,
                    code_hash=self._hash(updated_code)
                )

                log_info(f"[MULTI_FILE] Updated: {path}")
            else:
                log_info(f"[MULTI_FILE] No changes: {path}")
                # 🧠 still save metadata (important)
                self.project_memory.save(
                    path,
                    issues=[],
                    dependencies=dependencies,
                    code_hash=code_hash
                )
                
            
            
        except Exception as e:
            log_error(f"[MULTI_FILE] Failed processing {path}: {e}")
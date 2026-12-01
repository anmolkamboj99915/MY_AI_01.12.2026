from core.functions.logging.logger import log_info, log_error

# v2 components
from .code_signal_detector import CodeSignalDetector
from .chunk_manager import ChunkManager
from .knowledge_graph import KnowledgeGraph
from .cross_tech_mapper import CrossTechMapper
from .incremental_learning import IncrementalLearning
from .example_generator import ExampleGenerator
from .knowledge_compressor import KnowledgeCompressor
from .multi_hop_enricher import MultiHopEnricher
from .temporal_ranker import TemporalRanker
from .personalization_engine import PersonalizationEngine
from .project_context_adapter import ProjectContextAdapter
from .knowledge_validator import KnowledgeValidator


class EnhancementPipeline:
    """
    Stage 16–20 — Enhancement Pipeline (SINGLE FLOW EXTENSION)

    Purpose:
    - enhance retrieved chunks BEFORE ranking
    - keep orchestrator clean
    - inject intelligence WITHOUT creating new loops

    IMPORTANT:
    - NO retrieval
    - NO ranking
    - NO fallback loops
    - NO side effects outside allowed components

    Flow:
        chunks
          ↓
        code signal detection
          ↓
        chunk normalization / control
          ↓
        knowledge graph enrichment
          ↓
        cross-tech mapping
          ↓
        incremental learning (lightweight)
          ↓
        return enhanced chunks
    """

    def __init__(self):
        # ✅ PRE-DECLARE FIRST
        self.code_detector = None
        self.chunk_manager = None
        self.knowledge_graph = None
        self.cross_mapper = None
        self.incremental_learning = None

        self.example_generator = None
        self.compressor = None
        self.multi_hop = None
        self.temporal_ranker = None
        self.personalizer = None
        self.project_adapter = None
        self.validator = None
        
        try:
            
            self.code_detector = CodeSignalDetector()
            self.chunk_manager = ChunkManager()
            self.knowledge_graph = KnowledgeGraph()
            self.cross_mapper = CrossTechMapper()
            self.incremental_learning = IncrementalLearning()

            # ✅ ADD ALL NEW COMPONENTS HERE (NOT in except)
            self.example_generator = ExampleGenerator()
            self.compressor = KnowledgeCompressor()
            self.multi_hop = MultiHopEnricher()
            self.temporal_ranker = TemporalRanker()
            self.personalizer = PersonalizationEngine()
            self.project_adapter = ProjectContextAdapter()
            self.validator = KnowledgeValidator()

            log_info("[ENHANCEMENT_PIPELINE] Initialized")

        except Exception as e:
            log_error(f"[ENHANCEMENT_PIPELINE] Init failed → {e}")
            pass

    def run(self, query, chunks, techs=None, intent=None):
        """
        Enhances chunks in a SINGLE PASS
        """

        try:
            if not isinstance(chunks, (list, tuple)):
                return []

            if not isinstance(query, str):
                query = str(query or "")

            if not isinstance(techs, (list, tuple, set)):
                techs = []

            # ---------------------------
            # 1. CODE SIGNAL DETECTION
            # ---------------------------
            code_signal = None
            if self.code_detector:
                code_signal = self.code_detector.run(query, chunks)

            # ---------------------------
            # 2. CHUNK MANAGEMENT
            # (clean, normalize, limit noise)
            # ---------------------------
            if self.chunk_manager:
                processed = self.chunk_manager.run(
                    chunks=chunks,
                    code_signal=code_signal
                )
                if isinstance(processed, (list, tuple)):
                    chunks = processed

            # ---------------------------
            # 3. KNOWLEDGE GRAPH ENRICHMENT
            # ---------------------------
            if self.knowledge_graph:
                enriched = self.knowledge_graph.enrich(
                    chunks=chunks,
                    techs=techs
                )
                if isinstance(enriched, (list, tuple)):
                    chunks = enriched

            # ---------------------------
            # 4. CROSS-TECH MAPPING
            # ---------------------------
            if self.cross_mapper:
                mapped = self.cross_mapper.map(
                    chunks=chunks,
                    techs=techs
                )
                if isinstance(mapped, (list, tuple)):
                    chunks = mapped
                    
            # ---------------------------
            # 5. EXAMPLE GENERATION
            # ---------------------------
            if self.example_generator:
                generated = self.example_generator.run(
                    query=query,
                    chunks=chunks,
                    intent=intent
                )
                if isinstance(generated, (list, tuple)):
                    chunks = generated
                    
            # ---------------------------
            # 6. MULTI-HOP ENRICHMENT
            # ---------------------------
            if self.multi_hop:
                enriched = self.multi_hop.run(
                    query=query,
                    chunks=chunks
                )
                if isinstance(enriched, (list, tuple)):
                    chunks = enriched

            # ---------------------------
            # 7. KNOWLEDGE COMPRESSION
            # ---------------------------
            if self.compressor:
                compressed = self.compressor.run(chunks)
                if isinstance(compressed, (list, tuple)):
                    chunks = compressed
                    
            # ---------------------------
            # 8. TEMPORAL RANKING
            # ---------------------------
            if self.temporal_ranker:
                ranked = self.temporal_ranker.run(chunks)
                if isinstance(ranked, (list, tuple)):
                    chunks = ranked

            # ---------------------------
            # 9. PERSONALIZATION
            # ---------------------------
            if self.personalizer:
                personalized = self.personalizer.run(
                    chunks=chunks,
                    project_context=query,   # using refined query as proxy
                    intent=intent
                )
                if isinstance(personalized, (list, tuple)):
                    chunks = personalized
                    
            # ---------------------------
            # 10. PROJECT CONTEXT ADAPTATION
            # ---------------------------
            if self.project_adapter:
                adapted = self.project_adapter.run(
                    chunks=chunks,
                    project_context=query   # using refined query as proxy
                )
                if isinstance(adapted, (list, tuple)):
                    chunks = adapted
                    
            # ---------------------------
            # 11. KNOWLEDGE VALIDATION
            # ---------------------------
            if self.validator:
                validated = self.validator.run(chunks)
                if isinstance(validated, (list, tuple)):
                    chunks = validated

            # ---------------------------
            # 12. INCREMENTAL LEARNING
            # (lightweight — no blocking)
            # ---------------------------
            if self.incremental_learning:
                try:
                    self.incremental_learning.update(
                        query=query,
                        chunks=chunks,
                        techs=techs,
                        intent=intent
                    )
                except Exception:
                    pass  # NEVER break pipeline

            # ---------------------------
            # FINAL DEDUP (safety)
            # ---------------------------
            seen = set()
            final_chunks = []

            for c in chunks:
                if not isinstance(c, str):
                    c = str(c or "")

                cleaned = c.strip()
                if not cleaned:
                    continue

                key = cleaned.lower()

                if key in seen:
                    continue

                seen.add(key)
                final_chunks.append(cleaned)

            log_info(f"[ENHANCEMENT_PIPELINE] final_chunks={len(final_chunks)}")

            return final_chunks

        except Exception as e:
            log_error(f"[ENHANCEMENT_PIPELINE] Failed → {e}")
            return chunks if isinstance(chunks, (list, tuple)) else []
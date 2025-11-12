"""
HydraCompress - 126x Context Amplification Framework
"""

__version__ = "1.0.0"
__author__ = "HydraCompress Team"

from .core.hydracompress import HydraCompress
from .core.hydra_rag import HydraRAG
from .core.pattern_extractor import PatternExtractor
from .core.hierarchical_compressor import HierarchicalCompressor
from .core.meta_embeddings import MetaEmbeddingLayer
from .core.ground_truth import GroundTruthAnchor
from .core.format_preserving import FormatPreserver

from .storage.database_manager import DatabaseManager
from .models.ollama_interface import OllamaInterface
from .utils.timeout_handler import TimeoutHandler, ResourceManager, BatchProcessor

__all__ = [
    'HydraCompress',
    'HydraRAG',
    'PatternExtractor',
    'HierarchicalCompressor',
    'MetaEmbeddingLayer',
    'GroundTruthAnchor',
    'FormatPreserver',
    'DatabaseManager',
    'OllamaInterface',
    'TimeoutHandler',
    'ResourceManager',
    'BatchProcessor'
]
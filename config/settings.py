from typing import Optional
import os

# Simple settings implementation without pydantic
class Settings:
    def __init__(self):
        # Ollama configuration
        self.OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "mxbai-embed-large")
        self.GENERATION_MODEL = os.getenv("GENERATION_MODEL", "qwen2.5-coder:1.5b")
        
        # Database connections
        self.REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
        self.REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
        self.REDIS_DB = int(os.getenv("REDIS_DB", "0"))
        
        self.POSTGRES_HOST = os.getenv("POSTGRES_HOST", "127.0.0.1")
        self.POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
        self.POSTGRES_DB = os.getenv("POSTGRES_DB", "hydracompress")
        self.POSTGRES_USER = os.getenv("POSTGRES_USER", "hydra")
        self.POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "hydra123")
        
        self.SQLITE_PATH = os.getenv("SQLITE_PATH", "./hydracompress.db")
        
        self.CHROMADB_PATH = os.getenv("CHROMADB_PATH", "./chromadb")
        self.CHROMADB_COLLECTION = os.getenv("CHROMADB_COLLECTION", "hydra_embeddings")
        
        # Compression settings
        self.MAX_CONTEXT_SIZE = int(os.getenv("MAX_CONTEXT_SIZE", "128000"))
        self.COMPRESSION_RATIO_TARGET = float(os.getenv("COMPRESSION_RATIO_TARGET", "0.3"))
        self.SEMANTIC_THRESHOLD = float(os.getenv("SEMANTIC_THRESHOLD", "0.75"))
        
        # Task-specific compression limits
        self.MAX_COMPRESSION_GENERATE = float(os.getenv("MAX_COMPRESSION_GENERATE", "15.0"))  # Max 15x for generation
        self.MAX_COMPRESSION_ANALYZE = float(os.getenv("MAX_COMPRESSION_ANALYZE", "25.0"))  # Max 25x for analysis
        self.MAX_COMPRESSION_OVERVIEW = float(os.getenv("MAX_COMPRESSION_OVERVIEW", "50.0"))  # Max 50x for overview
        
        # Minimum character requirements by importance
        self.MIN_CHARS_CRITICAL = int(os.getenv("MIN_CHARS_CRITICAL", "2000"))  # Critical files need detail
        self.MIN_CHARS_SUPPORT = int(os.getenv("MIN_CHARS_SUPPORT", "1000"))  # Supporting files
        self.MIN_CHARS_REFERENCE = int(os.getenv("MIN_CHARS_REFERENCE", "500"))  # Reference files
        
        # Optimization settings
        self.CACHE_TTL = int(os.getenv("CACHE_TTL", "3600"))
        self.BATCH_SIZE = int(os.getenv("BATCH_SIZE", "32"))

# Create global settings instance
settings = Settings()
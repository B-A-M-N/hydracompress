#!/usr/bin/env python3
"""
Embedding Metadata Sidecar System
Tracks original document hashes and chunk IDs alongside compressed embeddings
Enables drift detection and re-embedding when content changes
"""

import hashlib
import json
import time
import pickle
import gzip
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
import numpy as np


@dataclass
class ChunkMetadata:
    """Metadata for a single chunk"""
    chunk_id: str
    original_hash: str
    document_id: str
    chunk_index: int
    start_offset: int
    end_offset: int
    chunk_size: int
    content_preview: str  # First 100 chars for debugging
    created_at: float
    last_verified: float
    embedding_version: str = "1.0"
    compression_ratio: float = 1.0
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for storage"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ChunkMetadata':
        """Create from dictionary"""
        return cls(**data)


@dataclass
class DocumentMetadata:
    """Metadata for a complete document"""
    document_id: str
    original_hash: str
    file_path: str
    total_chunks: int
    chunk_ids: List[str]
    created_at: float
    last_modified: float
    last_verified: float
    embedding_model: str = "default"
    embedding_version: str = "1.0"
    compression_enabled: bool = True
    original_size: int = 0
    compressed_size: int = 0
    
    def calculate_drift_hash(self) -> str:
        """Calculate a hash to detect drift"""
        drift_data = f"{self.original_hash}:{self.total_chunks}:{self.embedding_version}"
        return hashlib.sha256(drift_data.encode()).hexdigest()[:16]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for storage"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'DocumentMetadata':
        """Create from dictionary"""
        return cls(**data)


@dataclass
class EmbeddingMetadata:
    """Complete metadata for an embedding with sidecar info"""
    embedding_id: str
    document_metadata: DocumentMetadata
    chunk_metadata: Optional[ChunkMetadata]  # None if full document
    embedding_vector: Optional[np.ndarray]  # The actual embedding
    compressed_vector: Optional[bytes]  # Compressed version
    compression_method: str = "gzip"
    vector_dimension: int = 0
    created_at: float = field(default_factory=time.time)
    access_count: int = 0
    last_accessed: float = field(default_factory=time.time)
    
    def compress_embedding(self) -> bytes:
        """Compress the embedding vector"""
        if self.embedding_vector is None:
            return b''
        
        # Convert to bytes and compress
        vector_bytes = self.embedding_vector.tobytes()
        compressed = gzip.compress(vector_bytes, compresslevel=6)
        
        self.compressed_vector = compressed
        compression_ratio = len(vector_bytes) / len(compressed)
        
        return compressed
    
    def decompress_embedding(self) -> np.ndarray:
        """Decompress the embedding vector"""
        if self.compressed_vector is None:
            return np.array([])
        
        # Decompress and convert back to numpy array
        vector_bytes = gzip.decompress(self.compressed_vector)
        self.embedding_vector = np.frombuffer(vector_bytes, dtype=np.float32)
        
        return self.embedding_vector


class EmbeddingMetadataSidecar:
    """
    Manages metadata sidecars for embeddings
    Tracks document hashes, chunk IDs, and enables drift detection
    """
    
    def __init__(self, storage_path: str = "./embedding_metadata"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # In-memory caches
        self.document_metadata: Dict[str, DocumentMetadata] = {}
        self.chunk_metadata: Dict[str, ChunkMetadata] = {}
        self.embedding_metadata: Dict[str, EmbeddingMetadata] = {}
        
        # Drift tracking
        self.drift_threshold = 0.1  # 10% change triggers re-embedding
        self.verification_interval = 3600  # Check every hour
        
        # Version tracking
        self.current_version = "1.0"
        self.model_version = "default"
        
        # Load existing metadata
        self._load_metadata()
    
    def _load_metadata(self):
        """Load existing metadata from disk"""
        # Load document metadata
        doc_meta_file = self.storage_path / "document_metadata.json"
        if doc_meta_file.exists():
            with open(doc_meta_file, 'r') as f:
                data = json.load(f)
                for doc_id, doc_data in data.items():
                    self.document_metadata[doc_id] = DocumentMetadata.from_dict(doc_data)
        
        # Load chunk metadata
        chunk_meta_file = self.storage_path / "chunk_metadata.json"
        if chunk_meta_file.exists():
            with open(chunk_meta_file, 'r') as f:
                data = json.load(f)
                for chunk_id, chunk_data in data.items():
                    self.chunk_metadata[chunk_id] = ChunkMetadata.from_dict(chunk_data)
    
    def _save_metadata(self):
        """Save metadata to disk"""
        # Save document metadata
        doc_meta_file = self.storage_path / "document_metadata.json"
        doc_data = {doc_id: doc.to_dict() for doc_id, doc in self.document_metadata.items()}
        with open(doc_meta_file, 'w') as f:
            json.dump(doc_data, f, indent=2)
        
        # Save chunk metadata
        chunk_meta_file = self.storage_path / "chunk_metadata.json"
        chunk_data = {chunk_id: chunk.to_dict() for chunk_id, chunk in self.chunk_metadata.items()}
        with open(chunk_meta_file, 'w') as f:
            json.dump(chunk_data, f, indent=2)
    
    def calculate_document_hash(self, content: str) -> str:
        """Calculate hash for document content"""
        return hashlib.sha256(content.encode()).hexdigest()
    
    def calculate_chunk_hash(self, chunk: str) -> str:
        """Calculate hash for a chunk"""
        return hashlib.sha256(chunk.encode()).hexdigest()[:32]
    
    def generate_chunk_id(self, doc_id: str, chunk_index: int) -> str:
        """Generate unique chunk ID"""
        return f"{doc_id}_chunk_{chunk_index:04d}"
    
    def create_document_metadata(self, 
                                 document_id: str,
                                 file_path: str,
                                 content: str,
                                 chunks: Optional[List[str]] = None) -> DocumentMetadata:
        """Create metadata for a document"""
        doc_hash = self.calculate_document_hash(content)
        
        # Create chunk metadata if chunks provided
        chunk_ids = []
        if chunks:
            for i, chunk in enumerate(chunks):
                chunk_id = self.generate_chunk_id(document_id, i)
                chunk_meta = self.create_chunk_metadata(
                    chunk_id=chunk_id,
                    document_id=document_id,
                    chunk=chunk,
                    chunk_index=i,
                    start_offset=sum(len(c) for c in chunks[:i]),
                    end_offset=sum(len(c) for c in chunks[:i+1])
                )
                self.chunk_metadata[chunk_id] = chunk_meta
                chunk_ids.append(chunk_id)
        
        # Create document metadata
        doc_meta = DocumentMetadata(
            document_id=document_id,
            original_hash=doc_hash,
            file_path=file_path,
            total_chunks=len(chunks) if chunks else 1,
            chunk_ids=chunk_ids,
            created_at=time.time(),
            last_modified=time.time(),
            last_verified=time.time(),
            embedding_model=self.model_version,
            embedding_version=self.current_version,
            original_size=len(content),
            compressed_size=0  # Will be updated after compression
        )
        
        self.document_metadata[document_id] = doc_meta
        self._save_metadata()
        
        return doc_meta
    
    def create_chunk_metadata(self,
                             chunk_id: str,
                             document_id: str,
                             chunk: str,
                             chunk_index: int,
                             start_offset: int,
                             end_offset: int) -> ChunkMetadata:
        """Create metadata for a chunk"""
        chunk_hash = self.calculate_chunk_hash(chunk)
        
        chunk_meta = ChunkMetadata(
            chunk_id=chunk_id,
            original_hash=chunk_hash,
            document_id=document_id,
            chunk_index=chunk_index,
            start_offset=start_offset,
            end_offset=end_offset,
            chunk_size=len(chunk),
            content_preview=chunk[:100],
            created_at=time.time(),
            last_verified=time.time(),
            embedding_version=self.current_version
        )
        
        return chunk_meta
    
    def store_embedding_with_metadata(self,
                                     embedding_id: str,
                                     document_id: str,
                                     embedding_vector: np.ndarray,
                                     chunk_id: Optional[str] = None) -> EmbeddingMetadata:
        """Store an embedding with its metadata"""
        # Get document metadata
        if document_id not in self.document_metadata:
            raise ValueError(f"Document {document_id} not found in metadata")
        
        doc_meta = self.document_metadata[document_id]
        
        # Get chunk metadata if provided
        chunk_meta = None
        if chunk_id and chunk_id in self.chunk_metadata:
            chunk_meta = self.chunk_metadata[chunk_id]
        
        # Create embedding metadata
        emb_meta = EmbeddingMetadata(
            embedding_id=embedding_id,
            document_metadata=doc_meta,
            chunk_metadata=chunk_meta,
            embedding_vector=embedding_vector,
            compressed_vector=None,
            vector_dimension=len(embedding_vector)
        )
        
        # Compress the embedding
        emb_meta.compress_embedding()
        
        # Update document compressed size
        if emb_meta.compressed_vector:
            doc_meta.compressed_size += len(emb_meta.compressed_vector)
        
        # Store in cache
        self.embedding_metadata[embedding_id] = emb_meta
        
        # Save to disk
        self._save_embedding(embedding_id, emb_meta)
        
        return emb_meta
    
    def _save_embedding(self, embedding_id: str, emb_meta: EmbeddingMetadata):
        """Save embedding metadata to disk"""
        emb_file = self.storage_path / f"embedding_{embedding_id}.pkl"
        
        # Create serializable version
        save_data = {
            'embedding_id': emb_meta.embedding_id,
            'document_id': emb_meta.document_metadata.document_id,
            'chunk_id': emb_meta.chunk_metadata.chunk_id if emb_meta.chunk_metadata else None,
            'compressed_vector': emb_meta.compressed_vector,
            'vector_dimension': emb_meta.vector_dimension,
            'created_at': emb_meta.created_at,
            'compression_method': emb_meta.compression_method
        }
        
        with open(emb_file, 'wb') as f:
            pickle.dump(save_data, f)
    
    def detect_drift(self, document_id: str, current_content: str) -> Tuple[bool, float]:
        """
        Detect if document has drifted from original
        
        Returns:
            Tuple of (has_drifted, drift_percentage)
        """
        if document_id not in self.document_metadata:
            return True, 1.0  # New document, 100% drift
        
        doc_meta = self.document_metadata[document_id]
        current_hash = self.calculate_document_hash(current_content)
        
        # Check if hash changed
        if current_hash != doc_meta.original_hash:
            # Calculate drift percentage based on content difference
            original_size = doc_meta.original_size
            current_size = len(current_content)
            
            size_change = abs(current_size - original_size) / max(original_size, 1)
            
            # If size changed significantly or hash is different, it's drifted
            has_drifted = size_change > self.drift_threshold or current_hash != doc_meta.original_hash
            
            return has_drifted, size_change
        
        return False, 0.0
    
    def check_embedding_validity(self, embedding_id: str) -> Dict[str, Any]:
        """
        Check if an embedding is still valid
        
        Returns:
            Dictionary with validity status and details
        """
        if embedding_id not in self.embedding_metadata:
            return {
                'valid': False,
                'reason': 'Embedding not found',
                'needs_reembedding': True
            }
        
        emb_meta = self.embedding_metadata[embedding_id]
        doc_meta = emb_meta.document_metadata
        
        # Check version
        if doc_meta.embedding_version != self.current_version:
            return {
                'valid': False,
                'reason': 'Embedding version outdated',
                'needs_reembedding': True,
                'current_version': self.current_version,
                'embedding_version': doc_meta.embedding_version
            }
        
        # Check if verification is needed
        time_since_verification = time.time() - doc_meta.last_verified
        if time_since_verification > self.verification_interval:
            return {
                'valid': False,
                'reason': 'Verification needed',
                'needs_reembedding': False,
                'needs_verification': True,
                'last_verified': doc_meta.last_verified
            }
        
        return {
            'valid': True,
            'reason': 'Embedding is valid',
            'needs_reembedding': False
        }
    
    def get_embeddings_needing_refresh(self) -> List[str]:
        """Get list of embeddings that need refreshing"""
        embeddings_to_refresh = []
        
        for emb_id, emb_meta in self.embedding_metadata.items():
            validity = self.check_embedding_validity(emb_id)
            if not validity['valid'] or validity.get('needs_reembedding', False):
                embeddings_to_refresh.append(emb_id)
        
        return embeddings_to_refresh
    
    def update_embedding(self, 
                        embedding_id: str,
                        new_vector: np.ndarray,
                        new_content: Optional[str] = None) -> EmbeddingMetadata:
        """Update an existing embedding"""
        if embedding_id not in self.embedding_metadata:
            raise ValueError(f"Embedding {embedding_id} not found")
        
        emb_meta = self.embedding_metadata[embedding_id]
        doc_meta = emb_meta.document_metadata
        
        # Update vector
        emb_meta.embedding_vector = new_vector
        emb_meta.compress_embedding()
        
        # Update metadata
        doc_meta.last_modified = time.time()
        doc_meta.last_verified = time.time()
        doc_meta.embedding_version = self.current_version
        
        # Update hash if new content provided
        if new_content:
            doc_meta.original_hash = self.calculate_document_hash(new_content)
            doc_meta.original_size = len(new_content)
        
        # Save updates
        self._save_metadata()
        self._save_embedding(embedding_id, emb_meta)
        
        return emb_meta
    
    def get_metadata_stats(self) -> Dict[str, Any]:
        """Get statistics about stored metadata"""
        total_documents = len(self.document_metadata)
        total_chunks = len(self.chunk_metadata)
        total_embeddings = len(self.embedding_metadata)
        
        # Calculate storage sizes
        total_original_size = sum(doc.original_size for doc in self.document_metadata.values())
        total_compressed_size = sum(doc.compressed_size for doc in self.document_metadata.values())
        
        # Check validity
        embeddings_needing_refresh = self.get_embeddings_needing_refresh()
        
        compression_ratio = total_original_size / max(total_compressed_size, 1)
        
        return {
            'total_documents': total_documents,
            'total_chunks': total_chunks,
            'total_embeddings': total_embeddings,
            'total_original_size': total_original_size,
            'total_compressed_size': total_compressed_size,
            'compression_ratio': compression_ratio,
            'embeddings_needing_refresh': len(embeddings_needing_refresh),
            'storage_path': str(self.storage_path),
            'current_version': self.current_version,
            'model_version': self.model_version
        }
    
    def cleanup_orphaned_metadata(self) -> int:
        """Remove metadata for deleted documents"""
        removed_count = 0
        
        # Check each document metadata
        for doc_id in list(self.document_metadata.keys()):
            doc_meta = self.document_metadata[doc_id]
            
            # Check if file still exists
            if not Path(doc_meta.file_path).exists():
                # Remove document and associated chunks
                del self.document_metadata[doc_id]
                
                # Remove chunks
                for chunk_id in doc_meta.chunk_ids:
                    if chunk_id in self.chunk_metadata:
                        del self.chunk_metadata[chunk_id]
                
                # Remove embeddings
                for emb_id in list(self.embedding_metadata.keys()):
                    if self.embedding_metadata[emb_id].document_metadata.document_id == doc_id:
                        del self.embedding_metadata[emb_id]
                        removed_count += 1
        
        if removed_count > 0:
            self._save_metadata()
        
        return removed_count


# Example usage
if __name__ == "__main__":
    # Create sidecar manager
    sidecar = EmbeddingMetadataSidecar()
    
    # Example document
    test_content = "This is a test document for embedding metadata tracking."
    test_chunks = [
        "This is a test document",
        "for embedding metadata tracking."
    ]
    
    # Create document metadata
    doc_meta = sidecar.create_document_metadata(
        document_id="test_doc_001",
        file_path="./test.txt",
        content=test_content,
        chunks=test_chunks
    )
    
    print(f"Created document metadata: {doc_meta.document_id}")
    print(f"  Hash: {doc_meta.original_hash[:16]}...")
    print(f"  Chunks: {doc_meta.total_chunks}")
    
    # Create fake embedding
    fake_embedding = np.random.randn(768).astype(np.float32)
    
    # Store embedding with metadata
    emb_meta = sidecar.store_embedding_with_metadata(
        embedding_id="emb_001",
        document_id="test_doc_001",
        embedding_vector=fake_embedding,
        chunk_id=doc_meta.chunk_ids[0] if doc_meta.chunk_ids else None
    )
    
    print(f"\nStored embedding: {emb_meta.embedding_id}")
    print(f"  Vector dimension: {emb_meta.vector_dimension}")
    print(f"  Compressed size: {len(emb_meta.compressed_vector)} bytes")
    
    # Check drift
    modified_content = test_content + " This is additional content."
    has_drifted, drift_pct = sidecar.detect_drift("test_doc_001", modified_content)
    
    print(f"\nDrift detection:")
    print(f"  Has drifted: {has_drifted}")
    print(f"  Drift percentage: {drift_pct:.2%}")
    
    # Get statistics
    stats = sidecar.get_metadata_stats()
    print(f"\nMetadata statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
#!/usr/bin/env python3
"""
Semantic compression using dimensionality reduction
PCA, SVD, and quantization for meta-embeddings
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
import hashlib
from dataclasses import dataclass
from sklearn.decomposition import PCA, TruncatedSVD
from sklearn.preprocessing import StandardScaler
import ollama

@dataclass
class SemanticBlock:
    """Represents a semantically compressed code block"""
    file_id: str
    embedding: np.ndarray  # Original high-dim embedding
    reduced: np.ndarray    # Reduced dimension embedding
    quantized: bytes      # Quantized for storage
    semantic_hash: str    # For deduplication
    importance: float     # Semantic importance score
    tokens: int          # Token count

class SemanticCompressor:
    """
    Compress code using semantic embeddings and dimensionality reduction
    """
    
    def __init__(self, 
                 embedding_model: str = "mxbai-embed-large",
                 target_dim: int = 64,
                 quantization_bits: int = 8):
        """
        Args:
            embedding_model: Ollama embedding model
            target_dim: Target dimensions after reduction (from 1024/4096 → 64)
            quantization_bits: Bits for quantization (8 = 1 byte per dimension)
        """
        self.embedding_model = embedding_model
        self.target_dim = target_dim
        self.quantization_bits = quantization_bits
        
        # Initialize dimensionality reduction
        self.pca = PCA(n_components=min(target_dim, 128))
        self.svd = TruncatedSVD(n_components=target_dim)
        self.scaler = StandardScaler()
        
        # Cache for embeddings
        self.embedding_cache = {}
        self.reduction_matrix = None
        
    def get_embedding(self, text: str) -> np.ndarray:
        """Get embedding from Ollama"""
        # Check cache
        text_hash = hashlib.md5(text.encode()).hexdigest()
        if text_hash in self.embedding_cache:
            return self.embedding_cache[text_hash]
        
        try:
            # Get embedding from Ollama
            response = ollama.embeddings(
                model=self.embedding_model,
                prompt=text
            )
            embedding = np.array(response['embedding'])
            
            # Cache it
            self.embedding_cache[text_hash] = embedding
            return embedding
            
        except Exception as e:
            print(f"⚠️ Embedding failed: {e}")
            # Fallback: random embedding
            return np.random.randn(1024)
    
    def fit_reduction(self, code_blocks: List[str]) -> None:
        """
        Fit dimensionality reduction on corpus
        Learn the principal components from the codebase
        """
        print(f"🔬 Learning semantic space from {len(code_blocks)} blocks...")
        
        # Get embeddings for all blocks
        embeddings = []
        for block in code_blocks[:100]:  # Use sample for fitting
            emb = self.get_embedding(block)
            embeddings.append(emb)
        
        if not embeddings:
            return
        
        # Stack into matrix
        X = np.vstack(embeddings)
        
        # Fit scaler
        X_scaled = self.scaler.fit_transform(X)
        
        # Fit PCA to find principal components
        self.pca.fit(X_scaled)
        
        # Store reduction matrix for fast transform
        self.reduction_matrix = self.pca.components_[:self.target_dim]
        
        # Report variance preserved
        if hasattr(self.pca, 'explained_variance_ratio_'):
            variance_preserved = sum(self.pca.explained_variance_ratio_[:self.target_dim])
            print(f"  ✅ Preserving {variance_preserved*100:.1f}% variance in {self.target_dim}D")
    
    def reduce_embedding(self, embedding: np.ndarray) -> np.ndarray:
        """
        Reduce embedding dimensions using fitted PCA
        1024D → 64D (16x reduction)
        """
        if self.reduction_matrix is None:
            # Not fitted yet, use random projection
            return embedding[:self.target_dim]
        
        # Scale
        scaled = self.scaler.transform(embedding.reshape(1, -1))
        
        # Project to lower dimensions
        reduced = scaled @ self.reduction_matrix.T
        
        return reduced.flatten()
    
    def quantize_embedding(self, embedding: np.ndarray) -> bytes:
        """
        Quantize embedding to reduce storage
        Float32 → Int8 (4x reduction)
        """
        # Normalize to [-1, 1]
        norm = np.linalg.norm(embedding)
        if norm > 0:
            normalized = embedding / norm
        else:
            normalized = embedding
        
        # Quantize to int8 (-128 to 127)
        if self.quantization_bits == 8:
            quantized = (normalized * 127).astype(np.int8)
            # Store norm as first 4 bytes (float32)
            norm_bytes = np.float32(norm).tobytes()
            return norm_bytes + quantized.tobytes()
        else:
            # Other quantization levels not implemented
            return embedding.astype(np.float16).tobytes()
    
    def dequantize_embedding(self, quantized: bytes) -> np.ndarray:
        """Restore embedding from quantized form"""
        if self.quantization_bits == 8:
            # First 4 bytes are norm
            norm = np.frombuffer(quantized[:4], dtype=np.float32)[0]
            # Rest are quantized values
            values = np.frombuffer(quantized[4:], dtype=np.int8)
            # Restore
            normalized = values.astype(np.float32) / 127.0
            return normalized * norm
        else:
            return np.frombuffer(quantized, dtype=np.float16)
    
    def compress_semantic(self, code_blocks: Dict[str, str]) -> Dict[str, SemanticBlock]:
        """
        Compress code blocks using semantic embeddings
        
        Process:
        1. Embed each block (1024D)
        2. Reduce dimensions (64D) 
        3. Quantize (int8)
        4. Deduplicate similar blocks
        """
        # First, fit the reduction model
        self.fit_reduction(list(code_blocks.values()))
        
        compressed = {}
        seen_hashes = {}
        
        for file_id, content in code_blocks.items():
            # Get embedding
            embedding = self.get_embedding(content)
            
            # Reduce dimensions
            reduced = self.reduce_embedding(embedding)
            
            # Quantize
            quantized = self.quantize_embedding(reduced)
            
            # Semantic hash for deduplication
            semantic_hash = hashlib.md5(quantized).hexdigest()
            
            # Check for semantic duplicates
            if semantic_hash in seen_hashes:
                # Reference existing block
                compressed[file_id] = seen_hashes[semantic_hash]
                print(f"  ♻️ {file_id} → reuses {seen_hashes[semantic_hash].file_id}")
            else:
                # New semantic block
                block = SemanticBlock(
                    file_id=file_id,
                    embedding=embedding,
                    reduced=reduced,
                    quantized=quantized,
                    semantic_hash=semantic_hash,
                    importance=self._calculate_importance(reduced),
                    tokens=len(content) // 4  # Estimate
                )
                compressed[file_id] = block
                seen_hashes[semantic_hash] = block
        
        # Report compression
        original_size = sum(len(c) for c in code_blocks.values())
        compressed_size = len(seen_hashes) * (self.target_dim + 4)  # Reduced + norm
        
        print(f"\n📊 Semantic Compression Results:")
        print(f"  Files: {len(code_blocks)} → {len(seen_hashes)} unique")
        print(f"  Dimensions: 1024D → {self.target_dim}D")
        print(f"  Storage: {original_size:,} → {compressed_size:,} bytes")
        print(f"  Ratio: {original_size/compressed_size:.1f}x")
        
        return compressed
    
    def _calculate_importance(self, embedding: np.ndarray) -> float:
        """Calculate semantic importance score"""
        # Use L2 norm as proxy for information content
        return float(np.linalg.norm(embedding))
    
    def find_similar(self, 
                     query_embedding: np.ndarray,
                     compressed_blocks: Dict[str, SemanticBlock],
                     top_k: int = 10) -> List[Tuple[str, float]]:
        """
        Find semantically similar blocks using compressed embeddings
        """
        query_reduced = self.reduce_embedding(query_embedding)
        
        similarities = []
        for file_id, block in compressed_blocks.items():
            # Cosine similarity on reduced embeddings
            similarity = np.dot(query_reduced, block.reduced) / (
                np.linalg.norm(query_reduced) * np.linalg.norm(block.reduced) + 1e-8
            )
            similarities.append((file_id, similarity))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]


def test_semantic_compression():
    """Test semantic compression with dimensionality reduction"""
    
    print("🧪 SEMANTIC COMPRESSION TEST")
    print("=" * 60)
    
    # Create test code blocks
    test_blocks = {
        'module1.py': """
def process_data(items):
    results = []
    for item in items:
        results.append(item * 2)
    return results
""",
        'module2.py': """
def process_data(items):
    results = []
    for item in items:
        results.append(item * 3)  # Different multiplier
    return results
""",
        'module3.py': """
def analyze_data(data):
    # Completely different function
    return sum(data) / len(data)
""",
        'module4.py': """
def process_data(elements):
    # Similar to module1 but different variable names
    output = []
    for el in elements:
        output.append(el * 2)
    return output
"""
    }
    
    # Initialize compressor
    compressor = SemanticCompressor(
        target_dim=32,  # Aggressive reduction for test
        quantization_bits=8
    )
    
    # Compress
    compressed = compressor.compress_semantic(test_blocks)
    
    # Find similar blocks
    print("\n🔍 Semantic Similarity Search:")
    query = compressor.get_embedding(test_blocks['module1.py'])
    similar = compressor.find_similar(query, compressed, top_k=3)
    
    for file_id, similarity in similar:
        print(f"  {file_id}: {similarity:.3f} similarity")
    
    # Test quantization accuracy
    print("\n📏 Quantization Accuracy:")
    for file_id, block in compressed.items():
        # Dequantize and compare
        restored = compressor.dequantize_embedding(block.quantized)
        error = np.mean(np.abs(block.reduced - restored))
        print(f"  {file_id}: {error:.6f} mean absolute error")
        break  # Just test one
    
    return True


if __name__ == "__main__":
    import sys
    # Check for sklearn
    try:
        import sklearn
        success = test_semantic_compression()
    except ImportError:
        print("⚠️ scikit-learn not installed")
        print("Install with: pip install scikit-learn")
        success = False
    
    sys.exit(0 if success else 1)
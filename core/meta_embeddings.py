import numpy as np
from typing import List, Dict, Tuple, Optional
import json

try:
    import ollama
except ImportError:
    ollama = None

try:
    import redis
except ImportError:
    redis = None

try:
    import msgpack
except ImportError:
    msgpack = None

try:
    import lz4.frame
except ImportError:
    lz4 = None

try:
    from sklearn.decomposition import PCA
    from sklearn.cluster import MiniBatchKMeans
except ImportError:
    PCA = None
    MiniBatchKMeans = None

class MetaEmbeddingLayer:
    """
    Two-stage embedding clustering (NOT recursive)
    
    What this ACTUALLY does:
    1. Creates embeddings for text chunks
    2. Clusters similar embeddings together
    3. Stores one representative per cluster
    
    This is hierarchical clustering, not recursive embedding compression.
    """
    
    def __init__(self, ollama_host: str, redis_client: redis.Redis):
        self.ollama_client = ollama.Client(host=ollama_host)
        self.redis = redis_client
        self.embedding_model = "mxbai-embed-large"
        self.pca = None
        self.kmeans = None
        
    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding using Ollama mxbai-embed-large"""
        response = self.ollama_client.embeddings(
            model=self.embedding_model,
            prompt=text
        )
        return np.array(response['embedding'])
    
    def create_meta_embedding(self, embeddings: List[np.ndarray], 
                             reduction_dim: int = 256) -> Dict:
        """Create meta-embeddings from a collection of embeddings"""
        if not embeddings:
            return {}
        
        # Stack embeddings
        embedding_matrix = np.vstack(embeddings)
        
        # Check for edge cases
        n_samples, n_features = embedding_matrix.shape
        
        # Handle single sample or insufficient variance
        if n_samples <= 1:
            # Can't do PCA with single sample
            reduced_embeddings = embedding_matrix
        else:
            # Check variance
            variances = np.var(embedding_matrix, axis=0)
            if np.all(variances < 1e-10):
                # All embeddings are nearly identical
                reduced_embeddings = embedding_matrix
            else:
                # Safe to do PCA
                actual_components = min(reduction_dim, n_samples - 1, n_features)
                
                # Fit PCA if not already fitted or dimensions changed
                if self.pca is None or self.pca.n_components != actual_components:
                    self.pca = PCA(n_components=actual_components)
                    with np.errstate(divide='ignore', invalid='ignore'):
                        self.pca.fit(embedding_matrix)
                
                # Reduce dimensions
                reduced_embeddings = self.pca.transform(embedding_matrix)
        
        # Create cluster representatives
        n_clusters = min(10, len(embeddings))
        
        # Handle clustering edge cases
        if n_samples <= 1 or n_clusters <= 1:
            # Can't cluster single sample
            cluster_labels = [0] * n_samples
            cluster_centers = reduced_embeddings.tolist()
        else:
            if self.kmeans is None or self.kmeans.n_clusters != n_clusters:
                self.kmeans = MiniBatchKMeans(n_clusters=n_clusters, random_state=42)
            
            cluster_labels = self.kmeans.fit_predict(reduced_embeddings)
            cluster_centers = self.kmeans.cluster_centers_.tolist()
        
        # Store meta information
        meta_info = {
            "original_dim": embedding_matrix.shape[1],
            "reduced_dim": reduced_embeddings.shape[1],
            "n_embeddings": len(embeddings),
            "cluster_centers": cluster_centers,
            "cluster_labels": cluster_labels if isinstance(cluster_labels, list) else cluster_labels.tolist()
        }
        
        # Add PCA info only if PCA was actually used
        if self.pca is not None and n_samples > 1:
            meta_info.update({
                "pca_components": self.pca.components_.tolist() if hasattr(self.pca, 'components_') else [],
                "pca_mean": self.pca.mean_.tolist() if hasattr(self.pca, 'mean_') else [],
                "explained_variance_ratio": self.pca.explained_variance_ratio_.tolist() if hasattr(self.pca, 'explained_variance_ratio_') else []
            })
        
        # Compress and store
        compressed_embeddings = self._compress_embeddings(reduced_embeddings)
        meta_info["compressed_data"] = compressed_embeddings
        
        return meta_info
    
    def _compress_embeddings(self, embeddings: np.ndarray) -> bytes:
        """Compress embedding matrix for storage"""
        # Convert to float32 for size reduction
        embeddings_f32 = embeddings.astype(np.float32)
        
        # Serialize with msgpack
        packed = msgpack.packb(embeddings_f32.tolist())
        
        # Compress with LZ4
        compressed = lz4.frame.compress(packed)
        
        return compressed
    
    def _decompress_embeddings(self, compressed: bytes) -> np.ndarray:
        """Decompress stored embeddings"""
        # Decompress with LZ4
        decompressed = lz4.frame.decompress(compressed)
        
        # Unpack with msgpack
        unpacked = msgpack.unpackb(decompressed)
        
        # Convert back to numpy array
        return np.array(unpacked, dtype=np.float32)
    
    def store_meta_embedding(self, key: str, meta_embedding: Dict, ttl: int = 3600):
        """Store meta-embedding in Redis"""
        if not self.redis:
            return  # No Redis available
            
        try:
            # Separate compressed data from metadata
            compressed_data = meta_embedding.pop("compressed_data", None)
            
            # Store metadata as JSON
            self.redis.hset(f"meta:{key}", "metadata", json.dumps(meta_embedding))
            
            # Store compressed data separately
            if compressed_data:
                self.redis.hset(f"meta:{key}", "data", compressed_data)
            
            # Set TTL
            self.redis.expire(f"meta:{key}", ttl)
        except Exception:
            pass  # Redis not available, continue without caching
    
    def retrieve_meta_embedding(self, key: str) -> Optional[Dict]:
        """Retrieve meta-embedding from Redis"""
        if not self.redis:
            return None
            
        try:
            if not self.redis.exists(f"meta:{key}"):
                return None
            
            # Get metadata
            metadata_raw = self.redis.hget(f"meta:{key}", "metadata")
            if not metadata_raw:
                return None
            
            metadata = json.loads(metadata_raw)
            
            # Get compressed data
            compressed_data = self.redis.hget(f"meta:{key}", "data")
            if compressed_data:
                metadata["embeddings"] = self._decompress_embeddings(compressed_data)
            
            return metadata
        except Exception:
            return None
    
    def find_similar_in_meta(self, query_embedding: np.ndarray, 
                            meta_embedding: Dict, 
                            top_k: int = 5) -> List[Tuple[int, float]]:
        """Find most similar items within a meta-embedding"""
        if "embeddings" not in meta_embedding:
            return []
        
        embeddings = meta_embedding["embeddings"]
        
        # Reduce query embedding dimension if needed
        if self.pca and len(query_embedding) != embeddings.shape[1]:
            query_reduced = self.pca.transform(query_embedding.reshape(1, -1))[0]
        else:
            query_reduced = query_embedding
        
        # Calculate similarities
        similarities = np.dot(embeddings, query_reduced)
        similarities /= (np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query_reduced))
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        return [(idx, similarities[idx]) for idx in top_indices]
    
    def update_meta_embedding(self, key: str, new_embeddings: List[np.ndarray]):
        """Update existing meta-embedding with new data"""
        existing = self.retrieve_meta_embedding(key)
        
        if existing and "embeddings" in existing:
            # Combine old and new embeddings
            old_embeddings = existing["embeddings"]
            all_embeddings = np.vstack([old_embeddings, np.vstack(new_embeddings)])
            
            # Recreate meta-embedding
            updated_meta = self.create_meta_embedding(
                [all_embeddings[i] for i in range(len(all_embeddings))]
            )
        else:
            updated_meta = self.create_meta_embedding(new_embeddings)
        
        self.store_meta_embedding(key, updated_meta)
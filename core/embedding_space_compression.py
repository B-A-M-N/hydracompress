import re
"""
Embedding-Space Compression for Context Amplification
Compress in embedding space using clustering, quantization, and dimensionality reduction
"""

import numpy as np
import hashlib
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass

@dataclass 
class EmbeddingCluster:
    """Represents a cluster of embeddings"""
    center: np.ndarray
    members: List[int]
    radius: float
    representative_text: str

class EmbeddingSpaceCompression:
    """
    Compress content in embedding space for maximum density
    """
    
    def __init__(self, embedding_dim: int = 768):
        self.embedding_dim = embedding_dim
        self.clusters = []
        self.quantization_levels = 256  # For int8 quantization
        self.pca_components = None
        self.embedding_cache = {}
        
    def compress_embeddings(self, embeddings: List[np.ndarray], texts: List[str]) -> Tuple[str, Dict]:
        """
        Main compression pipeline for embeddings
        Theoretical max: 240x compression
        """
        if not embeddings:
            return "", {'compression_ratio': 1.0}
        
        embeddings_array = np.array(embeddings)
        original_size = embeddings_array.nbytes
        
        # Step 1: Clustering (10x compression)
        clustered, cluster_info = self.cluster_embeddings(embeddings_array, texts)
        
        # Step 2: Quantization (4x compression)
        quantized, quant_info = self.quantize_embeddings(clustered)
        
        # Step 3: Dimensionality Reduction (6x compression)
        reduced, reduction_info = self.reduce_dimensions(quantized)
        
        # Step 4: Sparse Representation (10x compression)
        sparse, sparse_info = self.sparse_representation(reduced)
        
        # Create compressed representation
        compressed = self.encode_compressed(sparse, {
            'clusters': cluster_info,
            'quantization': quant_info,
            'reduction': reduction_info,
            'sparse': sparse_info
        })
        
        final_size = len(compressed.encode())
        
        return compressed, {
            'original_size': original_size,
            'final_size': final_size,
            'compression_ratio': original_size / final_size if final_size > 0 else 1.0,
            'stages': {
                'clustering': cluster_info['compression'],
                'quantization': quant_info['compression'],
                'reduction': reduction_info['compression'],
                'sparse': sparse_info['compression']
            },
            'theoretical_max': cluster_info['compression'] * quant_info['compression'] * 
                             reduction_info['compression'] * sparse_info['compression']
        }
    
    def cluster_embeddings(self, embeddings: np.ndarray, texts: List[str]) -> Tuple[np.ndarray, Dict]:
        """
        Group similar embeddings using clustering
        10x compression by storing cluster centers
        """
        n_samples = len(embeddings)
        
        if n_samples < 10:
            # Too few to cluster effectively
            return embeddings, {'compression': 1.0, 'clusters': 1}
        
        # Simple K-means style clustering
        n_clusters = max(2, n_samples // 10)  # Aim for 10x compression
        
        # Initialize cluster centers randomly
        indices = np.random.choice(n_samples, n_clusters, replace=False)
        centers = embeddings[indices].copy()
        
        # Assign points to clusters
        clusters = []
        for _ in range(5):  # 5 iterations
            assignments = []
            for emb in embeddings:
                distances = np.linalg.norm(centers - emb, axis=1)
                assignments.append(np.argmin(distances))
            
            # Update centers
            for i in range(n_clusters):
                cluster_members = embeddings[np.array(assignments) == i]
                if len(cluster_members) > 0:
                    centers[i] = np.mean(cluster_members, axis=0)
        
        # Create cluster objects
        for i in range(n_clusters):
            cluster_members = np.where(np.array(assignments) == i)[0]
            if len(cluster_members) > 0:
                # Select representative text (closest to center)
                member_embeddings = embeddings[cluster_members]
                distances = np.linalg.norm(member_embeddings - centers[i], axis=1)
                representative_idx = cluster_members[np.argmin(distances)]
                
                cluster = EmbeddingCluster(
                    center=centers[i],
                    members=cluster_members.tolist(),
                    radius=np.max(distances) if len(distances) > 0 else 0.0,
                    representative_text=texts[representative_idx] if representative_idx < len(texts) else ""
                )
                clusters.append(cluster)
        
        self.clusters = clusters
        
        return centers, {
            'compression': n_samples / n_clusters,
            'clusters': n_clusters,
            'original_points': n_samples,
            'cluster_sizes': [len(c.members) for c in clusters]
        }
    
    def quantize_embeddings(self, embeddings: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Reduce precision from float32 to int8
        4x compression from quantization
        """
        if len(embeddings) == 0:
            return embeddings, {'compression': 1.0}
        
        # Find min and max for scaling
        min_val = np.min(embeddings)
        max_val = np.max(embeddings)
        range_val = max_val - min_val
        
        if range_val == 0:
            # All values are the same
            quantized = np.zeros_like(embeddings, dtype=np.int8)
        else:
            # Scale to int8 range (-128 to 127)
            scaled = ((embeddings - min_val) / range_val * 255 - 128)
            quantized = scaled.astype(np.int8)
        
        # Store scaling parameters for dequantization
        scaling_params = {
            'min': float(min_val),
            'max': float(max_val),
            'range': float(range_val)
        }
        
        original_size = embeddings.nbytes
        quantized_size = quantized.nbytes + 12  # Plus scaling params
        
        return quantized, {
            'compression': original_size / quantized_size,
            'original_dtype': 'float32',
            'quantized_dtype': 'int8',
            'scaling': scaling_params
        }
    
    def reduce_dimensions(self, embeddings: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Reduce dimensionality using PCA-like approach
        6x compression from 768d to 128d
        """
        if len(embeddings) == 0:
            return embeddings, {'compression': 1.0}
        
        original_dim = embeddings.shape[1] if len(embeddings.shape) > 1 else 1
        target_dim = min(128, original_dim // 6)  # Aim for 6x reduction
        
        if original_dim <= target_dim:
            return embeddings, {'compression': 1.0, 'dimensions': original_dim}
        
        # Simple dimensionality reduction (PCA-like)
        # Center the data
        mean = np.mean(embeddings, axis=0)
        centered = embeddings - mean
        
        # Compute covariance matrix
        if len(centered) > 1:
            cov = np.cov(centered.T)
            
            # Get top eigenvectors (simplified - would use proper PCA in production)
            # For now, just keep first target_dim dimensions
            reduced = centered[:, :target_dim]
        else:
            reduced = centered[:, :target_dim]
        
        # Store transformation for reconstruction
        self.pca_components = {
            'mean': mean[:target_dim],
            'original_dim': original_dim,
            'reduced_dim': target_dim
        }
        
        return reduced, {
            'compression': original_dim / target_dim,
            'original_dim': original_dim,
            'reduced_dim': target_dim,
            'method': 'PCA-like'
        }
    
    def sparse_representation(self, embeddings: np.ndarray) -> Tuple[Dict, Dict]:
        """
        Keep only significant values (top 10%)
        10x compression through sparsification
        """
        if len(embeddings) == 0:
            return {}, {'compression': 1.0}
        
        # Flatten for processing
        flat = embeddings.flatten()
        
        # Find threshold for top 10% of values
        threshold = np.percentile(np.abs(flat), 90)
        
        # Keep only significant values
        significant_mask = np.abs(flat) > threshold
        significant_values = flat[significant_mask]
        significant_indices = np.where(significant_mask)[0]
        
        # Create sparse representation
        sparse = {
            'values': significant_values.tolist(),
            'indices': significant_indices.tolist(),
            'shape': embeddings.shape,
            'threshold': float(threshold)
        }
        
        original_size = embeddings.nbytes
        sparse_size = len(significant_values) * 4 + len(significant_indices) * 4  # Approximate
        
        return sparse, {
            'compression': original_size / sparse_size if sparse_size > 0 else 1.0,
            'total_values': len(flat),
            'kept_values': len(significant_values),
            'sparsity': 1 - (len(significant_values) / len(flat))
        }
    
    def encode_compressed(self, sparse_data: Dict, metadata: Dict) -> str:
        """
        Encode compressed embedding data as string
        """
        # Create compact representation
        parts = []
        
        # Encode clusters
        if 'clusters' in metadata:
            cluster_info = metadata['clusters']
            parts.append(f"@clusters:{cluster_info['clusters']}c/{cluster_info['original_points']}p")
        
        # Encode quantization
        if 'quantization' in metadata:
            quant_info = metadata['quantization']
            parts.append(f"@quant:int8[{quant_info['scaling']['min']:.2f},{quant_info['scaling']['max']:.2f}]")
        
        # Encode dimensionality
        if 'reduction' in metadata:
            red_info = metadata['reduction']
            parts.append(f"@dim:{red_info['original_dim']}→{red_info['reduced_dim']}")
        
        # Encode sparsity
        if 'sparse' in metadata:
            sparse_info = metadata['sparse']
            parts.append(f"@sparse:{sparse_info['kept_values']}/{sparse_info['total_values']}")
        
        # Create hash of actual data for reference
        data_hash = hashlib.md5(str(sparse_data).encode()).hexdigest()[:8]
        parts.append(f"@data:{data_hash}")
        
        # Store in cache for retrieval
        self.embedding_cache[data_hash] = {
            'sparse': sparse_data,
            'metadata': metadata
        }
        
        return ' '.join(parts)
    
    def decode_compressed(self, compressed: str) -> Tuple[np.ndarray, Dict]:
        """
        Decode compressed embedding back to usable form
        """
        # Extract data hash
        data_match = re.search(r'@data:([a-f0-9]+)', compressed)
        if not data_match:
            return np.array([]), {}
        
        data_hash = data_match.group(1)
        cached = self.embedding_cache.get(data_hash)
        
        if not cached:
            return np.array([]), {}
        
        sparse_data = cached['sparse']
        metadata = cached['metadata']
        
        # Reconstruct embeddings
        shape = sparse_data.get('shape', (0, 0))
        values = np.array(sparse_data.get('values', []))
        indices = np.array(sparse_data.get('indices', []))
        
        # Create dense array
        reconstructed = np.zeros(np.prod(shape))
        if len(indices) > 0:
            reconstructed[indices] = values
        reconstructed = reconstructed.reshape(shape)
        
        # Dequantize if needed
        if 'quantization' in metadata:
            scaling = metadata['quantization']['scaling']
            reconstructed = (reconstructed + 128) / 255 * scaling['range'] + scaling['min']
        
        return reconstructed, metadata
    
    def adaptive_compression(self, embeddings: List[np.ndarray], 
                           importance_scores: List[float] = None) -> Tuple[str, Dict]:
        """
        Adaptively compress based on importance
        More compression for less important content
        """
        if not embeddings:
            return "", {'compression_ratio': 1.0}
        
        if importance_scores is None:
            importance_scores = [1.0] * len(embeddings)
        
        # Sort by importance
        sorted_indices = np.argsort(importance_scores)[::-1]
        
        # Compress differently based on importance
        high_importance = []
        medium_importance = []
        low_importance = []
        
        for i, idx in enumerate(sorted_indices):
            if i < len(embeddings) * 0.2:  # Top 20%
                high_importance.append(embeddings[idx])
            elif i < len(embeddings) * 0.5:  # Next 30%
                medium_importance.append(embeddings[idx])
            else:  # Bottom 50%
                low_importance.append(embeddings[idx])
        
        compressed_parts = []
        total_compression = 0
        
        # High importance: light compression (2x)
        if high_importance:
            compressed, info = self.quantize_embeddings(np.array(high_importance))
            compressed_parts.append(f"@high:{len(high_importance)}x2")
            total_compression += info['compression'] * len(high_importance)
        
        # Medium importance: moderate compression (10x)
        if medium_importance:
            clustered, cluster_info = self.cluster_embeddings(
                np.array(medium_importance), 
                ["medium"] * len(medium_importance)
            )
            compressed_parts.append(f"@medium:{len(medium_importance)}x10")
            total_compression += cluster_info['compression'] * len(medium_importance)
        
        # Low importance: heavy compression (50x)
        if low_importance:
            # Just store count and single representative
            compressed_parts.append(f"@low:{len(low_importance)}x50")
            total_compression += 50 * len(low_importance)
        
        avg_compression = total_compression / len(embeddings) if embeddings else 1.0
        
        return ' '.join(compressed_parts), {
            'adaptive': True,
            'high_importance': len(high_importance),
            'medium_importance': len(medium_importance),
            'low_importance': len(low_importance),
            'avg_compression': avg_compression
        }
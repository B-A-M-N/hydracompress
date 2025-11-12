"""
Full Semantic Clustering with Embeddings
Uses Ollama embeddings for true semantic compression
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
# Note: sklearn imports removed - using numpy-based clustering instead
# Ollama provides embeddings but not sklearn integration
import ollama
import hashlib
import time
from collections import defaultdict

class SemanticClusteringCompressor:
    """
    Semantic clustering using actual embeddings from Ollama
    """
    
    def __init__(self, ollama_host: str = "http://localhost:11434"):
        self.ollama_host = ollama_host
        self.embedding_model = "mxbai-embed-large"
        
        # Ollama client
        try:
            self.client = ollama.Client(host=ollama_host)
            self.embedding_available = self._test_embedding()
        except:
            self.client = None
            self.embedding_available = False
            print("⚠️ Ollama not available, using fallback embeddings")
        
        # Caching
        self.embedding_cache = {}
        self.cluster_cache = {}
        
        # Clustering parameters
        self.min_cluster_size = 2
        self.similarity_threshold = 0.85
        
    def _test_embedding(self) -> bool:
        """Test if embedding model is available"""
        try:
            response = self.client.embeddings(
                model=self.embedding_model,
                prompt="test"
            )
            return 'embedding' in response
        except:
            return False
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for text using Ollama
        """
        # Check cache
        text_hash = hashlib.md5(text.encode()).hexdigest()
        if text_hash in self.embedding_cache:
            return self.embedding_cache[text_hash]
        
        if self.embedding_available:
            try:
                # Use Ollama
                response = self.client.embeddings(
                    model=self.embedding_model,
                    prompt=text
                )
                embedding = np.array(response['embedding'])
                
            except Exception as e:
                print(f"❌ Embedding generation failed: {e}")
                embedding = self._fallback_embedding(text)
        else:
            # Use fallback
            embedding = self._fallback_embedding(text)
        
        # Cache
        self.embedding_cache[text_hash] = embedding
        return embedding
    
    def _fallback_embedding(self, text: str) -> np.ndarray:
        """
        Fallback embedding generation using simple features
        """
        # Simple feature extraction
        features = []
        
        # Character n-grams
        for n in [2, 3, 4]:
            ngrams = [text[i:i+n] for i in range(len(text)-n+1)]
            ngram_features = np.zeros(256)
            for ng in ngrams[:100]:  # Limit for speed
                hash_val = hash(ng) % 256
                ngram_features[hash_val] += 1
            features.extend(ngram_features / max(1, len(ngrams)))
        
        # Word features
        words = text.lower().split()
        word_features = np.zeros(512)
        for word in words[:50]:
            hash_val = hash(word) % 512
            word_features[hash_val] += 1
        features.extend(word_features / max(1, len(words)))
        
        return np.array(features)
    
    def compress_with_semantic_clustering(self, content: str, 
                                         chunk_size: int = 500) -> Tuple[str, Dict, Dict]:
        """
        Compress using semantic clustering
        
        Args:
            content: Content to compress
            chunk_size: Size of chunks for embedding
        
        Returns:
            Compressed content, patterns, and metrics
        """
        print("\n🧠 Semantic Clustering Compression")
        start_time = time.time()
        
        # Chunk content
        chunks = self._create_chunks(content, chunk_size)
        print(f"  Created {len(chunks)} chunks")
        
        # Generate embeddings
        embeddings = []
        for i, chunk in enumerate(chunks):
            if i % 10 == 0 and i > 0:
                print(f"  Generated {i}/{len(chunks)} embeddings...")
            embedding = self.generate_embedding(chunk)
            embeddings.append(embedding)
        
        embeddings = np.array(embeddings)
        print(f"  Generated {len(embeddings)} embeddings")
        
        # Cluster embeddings
        clusters = self._cluster_embeddings(embeddings)
        print(f"  Found {len(set(clusters))} clusters")
        
        # Create compressed representation
        compressed, patterns = self._create_compressed_representation(
            chunks, clusters, embeddings
        )
        
        # Calculate metrics
        processing_time = time.time() - start_time
        metrics = {
            'original_size': len(content),
            'compressed_size': len(compressed),
            'compression_ratio': len(content) / max(1, len(compressed)),
            'chunks': len(chunks),
            'clusters': len(set(clusters)),
            'processing_time': processing_time,
            'embeddings_generated': len(embeddings)
        }
        
        print(f"  ✅ Compression ratio: {metrics['compression_ratio']:.2f}x")
        
        return compressed, patterns, metrics
    
    def _create_chunks(self, content: str, chunk_size: int) -> List[str]:
        """Create semantic chunks from content"""
        chunks = []
        
        # Try to chunk on natural boundaries
        lines = content.split('\n')
        current_chunk = ""
        
        for line in lines:
            if len(current_chunk) + len(line) <= chunk_size:
                current_chunk += line + "\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = line + "\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        # Handle very long lines
        final_chunks = []
        for chunk in chunks:
            if len(chunk) > chunk_size * 2:
                # Split long chunks
                for i in range(0, len(chunk), chunk_size):
                    final_chunks.append(chunk[i:i+chunk_size])
            else:
                final_chunks.append(chunk)
        
        return final_chunks
    
    def _cluster_embeddings(self, embeddings: np.ndarray) -> List[int]:
        """Cluster embeddings using numpy-based algorithms"""
        n_samples = len(embeddings)
        
        if n_samples < 2:
            return [0] * n_samples
        
        # Calculate similarity matrix using numpy
        similarity_matrix = self._calculate_similarity_matrix(embeddings)
        
        # Use simple clustering based on similarity threshold
        clusters = self._threshold_clustering(similarity_matrix)
        
        return clusters
    
    def _calculate_similarity_matrix(self, embeddings: np.ndarray) -> np.ndarray:
        """Calculate cosine similarity matrix using numpy"""
        # Normalize embeddings
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        normalized = embeddings / (norms + 1e-10)
        
        # Calculate cosine similarity
        similarity_matrix = np.dot(normalized, normalized.T)
        
        return similarity_matrix
    
    def _threshold_clustering(self, similarity_matrix: np.ndarray) -> List[int]:
        """Simple threshold-based clustering"""
        n_samples = len(similarity_matrix)
        clusters = [-1] * n_samples
        cluster_id = 0
        
        for i in range(n_samples):
            if clusters[i] == -1:
                # Start new cluster
                clusters[i] = cluster_id
                
                # Find similar items
                for j in range(i + 1, n_samples):
                    if clusters[j] == -1 and similarity_matrix[i, j] >= self.similarity_threshold:
                        clusters[j] = cluster_id
                
                cluster_id += 1
        
        return clusters
    
    def _simple_kmeans(self, embeddings: np.ndarray, k: int, max_iters: int = 100) -> List[int]:
        """Simple k-means implementation using numpy"""
        n_samples = len(embeddings)
        
        # Initialize centroids randomly
        indices = np.random.choice(n_samples, k, replace=False)
        centroids = embeddings[indices].copy()
        
        clusters = np.zeros(n_samples, dtype=int)
        
        for _ in range(max_iters):
            # Assign points to nearest centroid
            old_clusters = clusters.copy()
            
            for i in range(n_samples):
                distances = np.linalg.norm(embeddings[i] - centroids, axis=1)
                clusters[i] = np.argmin(distances)
            
            # Update centroids
            for j in range(k):
                cluster_points = embeddings[clusters == j]
                if len(cluster_points) > 0:
                    centroids[j] = np.mean(cluster_points, axis=0)
            
            # Check convergence
            if np.array_equal(clusters, old_clusters):
                break
        
        return clusters.tolist()
    
    def _find_elbow(self, values: List[float]) -> int:
        """Find elbow point in values"""
        if len(values) < 3:
            return 0
        
        # Calculate differences
        diffs = [values[i] - values[i+1] for i in range(len(values)-1)]
        
        # Find point where improvement drops significantly
        for i in range(len(diffs)-1):
            if diffs[i+1] < diffs[i] * 0.5:  # 50% drop in improvement
                return i
        
        # Default to middle
        return len(values) // 2
    
    def _create_compressed_representation(self, chunks: List[str], 
                                         clusters: List[int],
                                         embeddings: np.ndarray) -> Tuple[str, Dict]:
        """Create compressed representation using clusters"""
        patterns = {}
        compressed_parts = []
        
        # Group chunks by cluster
        cluster_groups = defaultdict(list)
        for i, cluster_id in enumerate(clusters):
            cluster_groups[cluster_id].append(i)
        
        # Process each cluster
        for cluster_id, chunk_indices in cluster_groups.items():
            if len(chunk_indices) == 1:
                # Single chunk - no compression
                compressed_parts.append(chunks[chunk_indices[0]])
            else:
                # Multiple similar chunks - compress
                # Find centroid chunk
                cluster_embeddings = embeddings[chunk_indices]
                centroid = np.mean(cluster_embeddings, axis=0)
                
                # Find chunk closest to centroid
                distances = [np.linalg.norm(emb - centroid) 
                           for emb in cluster_embeddings]
                representative_idx = chunk_indices[np.argmin(distances)]
                representative_chunk = chunks[representative_idx]
                
                # Create reference
                ref = f"@sem_cluster_{cluster_id}"
                patterns[ref] = {
                    'representative': representative_chunk,
                    'indices': chunk_indices,
                    'similarity': self._calculate_cluster_similarity(
                        cluster_embeddings
                    )
                }
                
                # Add compressed representation
                for idx in chunk_indices:
                    if idx == representative_idx:
                        compressed_parts.append(f"{ref}:primary")
                    else:
                        # Calculate difference from representative
                        diff = self._calculate_difference(
                            chunks[idx], 
                            representative_chunk
                        )
                        if diff:
                            compressed_parts.append(f"{ref}:variant:{diff}")
                        else:
                            compressed_parts.append(ref)
        
        compressed = "\n".join(compressed_parts)
        return compressed, patterns
    
    def _calculate_cluster_similarity(self, embeddings: np.ndarray) -> float:
        """Calculate average similarity within cluster"""
        if len(embeddings) < 2:
            return 1.0
        
        # Calculate pairwise similarities using numpy
        similarity_matrix = self._calculate_similarity_matrix(embeddings)
        
        # Get upper triangle (excluding diagonal)
        upper_triangle = np.triu(similarity_matrix, k=1)
        similarities = upper_triangle[upper_triangle > 0]
        
        return np.mean(similarities) if len(similarities) > 0 else 1.0
    
    def _calculate_difference(self, chunk1: str, chunk2: str) -> Optional[str]:
        """Calculate difference between chunks"""
        # Simple diff - in real implementation would use proper diff algorithm
        if len(chunk1) == len(chunk2):
            return None
        
        # Return length difference for now
        diff = len(chunk1) - len(chunk2)
        return f"len_diff:{diff}"
    
    def decompress_semantic(self, compressed: str, patterns: Dict) -> str:
        """Decompress semantically compressed content"""
        lines = compressed.split('\n')
        decompressed_parts = []
        
        for line in lines:
            if line.startswith('@sem_cluster_'):
                # Parse cluster reference
                parts = line.split(':')
                ref = parts[0]
                
                if ref in patterns:
                    pattern_info = patterns[ref]
                    representative = pattern_info['representative']
                    
                    if len(parts) == 1:
                        # Simple reference
                        decompressed_parts.append(representative)
                    elif parts[1] == 'primary':
                        # Primary representative
                        decompressed_parts.append(representative)
                    elif parts[1] == 'variant':
                        # Variant with difference
                        # In real implementation, would apply diff
                        decompressed_parts.append(representative)
                else:
                    decompressed_parts.append(line)
            else:
                decompressed_parts.append(line)
        
        return '\n'.join(decompressed_parts)
    
    def analyze_semantic_similarity(self, documents: List[str]) -> Dict:
        """
        Analyze semantic similarity across documents
        """
        print("\n📊 Analyzing semantic similarity...")
        
        # Generate embeddings for all documents
        embeddings = []
        for i, doc in enumerate(documents):
            print(f"  Processing document {i+1}/{len(documents)}")
            # Use document summary for efficiency
            summary = doc[:1000] if len(doc) > 1000 else doc
            embedding = self.generate_embedding(summary)
            embeddings.append(embedding)
        
        embeddings = np.array(embeddings)
        
        # Calculate similarity matrix using numpy
        similarity_matrix = self._calculate_similarity_matrix(embeddings)
        
        # Find highly similar document pairs
        similar_pairs = []
        for i in range(len(documents)):
            for j in range(i+1, len(documents)):
                similarity = similarity_matrix[i, j]
                if similarity > self.similarity_threshold:
                    similar_pairs.append((i, j, similarity))
        
        # Sort by similarity
        similar_pairs.sort(key=lambda x: x[2], reverse=True)
        
        # Calculate statistics
        avg_similarity = np.mean(similarity_matrix[np.triu_indices_from(similarity_matrix, k=1)])
        max_similarity = np.max(similarity_matrix[np.triu_indices_from(similarity_matrix, k=1)])
        
        return {
            'document_count': len(documents),
            'average_similarity': float(avg_similarity),
            'max_similarity': float(max_similarity),
            'similar_pairs': similar_pairs[:10],  # Top 10
            'similarity_distribution': {
                'very_high': float(np.sum(similarity_matrix > 0.9) / 2),
                'high': float(np.sum((similarity_matrix > 0.7) & (similarity_matrix <= 0.9)) / 2),
                'medium': float(np.sum((similarity_matrix > 0.5) & (similarity_matrix <= 0.7)) / 2),
                'low': float(np.sum(similarity_matrix <= 0.5) / 2)
            }
        }
    
    def optimize_clustering_parameters(self, sample_content: str) -> Dict:
        """
        Optimize clustering parameters for better compression
        """
        print("\n🔧 Optimizing clustering parameters...")
        
        best_params = {
            'chunk_size': 500,
            'similarity_threshold': 0.85,
            'min_cluster_size': 2
        }
        best_ratio = 0
        
        # Try different parameters
        chunk_sizes = [200, 500, 1000]
        thresholds = [0.7, 0.8, 0.85, 0.9]
        
        for chunk_size in chunk_sizes:
            for threshold in thresholds:
                self.similarity_threshold = threshold
                
                try:
                    _, _, metrics = self.compress_with_semantic_clustering(
                        sample_content, chunk_size
                    )
                    
                    ratio = metrics['compression_ratio']
                    if ratio > best_ratio:
                        best_ratio = ratio
                        best_params = {
                            'chunk_size': chunk_size,
                            'similarity_threshold': threshold,
                            'min_cluster_size': self.min_cluster_size
                        }
                except:
                    continue
        
        # Apply best parameters
        self.similarity_threshold = best_params['similarity_threshold']
        self.min_cluster_size = best_params['min_cluster_size']
        
        print(f"  ✅ Optimal parameters found:")
        print(f"     Chunk size: {best_params['chunk_size']}")
        print(f"     Similarity threshold: {best_params['similarity_threshold']}")
        print(f"     Best ratio achieved: {best_ratio:.2f}x")
        
        return best_params
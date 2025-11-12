#!/usr/bin/env python3
"""
Ablation Test: Compare embedding strategies for compressed code
1. Store compressed vectors directly (no re-embedding)
2. Store compressed+embedded (meta-embedding)
3. Compare retrieval accuracy vs baseline uncompressed embeddings
"""

import sys
import numpy as np
from typing import List, Dict, Tuple
import hashlib
from dataclasses import dataclass
from sklearn.metrics.pairwise import cosine_similarity
import time

sys.path.insert(0, '.')

from core.unified_task_detector import UnifiedTaskDetector
from core.generation_optimized_compression import TaskOptimizedCompression


@dataclass
class TestResult:
    method: str
    storage_size: int
    embedding_time: float
    retrieval_accuracy: float
    top1_accuracy: float
    top5_accuracy: float
    mean_rank: float
    compression_ratio: float


class EmbeddingAblation:
    """Test different embedding strategies for compressed code"""
    
    def __init__(self):
        self.compressor = TaskOptimizedCompression()
        self.detector = UnifiedTaskDetector()
        
    def create_mock_embedding(self, text: str, dim: int = 768) -> np.ndarray:
        """Create a deterministic mock embedding from text"""
        # Use hash for deterministic "embedding"
        hash_val = hashlib.sha256(text.encode()).hexdigest()
        
        # Convert hash to numbers
        np.random.seed(int(hash_val[:8], 16))
        embedding = np.random.randn(dim)
        
        # Normalize
        embedding = embedding / np.linalg.norm(embedding)
        return embedding
    
    def compress_text(self, text: str, ratio: float = 0.37) -> str:
        """Compress text using HydraCompress"""
        # Simple compression simulation
        target_size = int(len(text) * ratio)
        
        # Take important parts (beginning, middle, end)
        if len(text) <= target_size:
            return text
            
        part_size = target_size // 3
        compressed = (
            text[:part_size] + 
            "\n[...compressed...]\n" +
            text[len(text)//2 - part_size//2:len(text)//2 + part_size//2] +
            "\n[...compressed...]\n" +
            text[-part_size:]
        )
        return compressed[:target_size]
    
    def test_baseline_uncompressed(self, documents: List[str]) -> Dict:
        """Test baseline: embed original uncompressed documents"""
        print("\n1. BASELINE: Uncompressed Embeddings")
        print("-" * 40)
        
        start_time = time.time()
        embeddings = []
        total_size = 0
        
        for doc in documents:
            # Embed full document
            embedding = self.create_mock_embedding(doc)
            embeddings.append(embedding)
            total_size += len(doc) + embedding.nbytes
        
        embed_time = time.time() - start_time
        
        print(f"   Storage size: {total_size:,} bytes")
        print(f"   Embedding time: {embed_time:.3f}s")
        print(f"   Vectors: {len(embeddings)} x {embeddings[0].shape[0]}D")
        
        return {
            'embeddings': np.array(embeddings),
            'size': total_size,
            'time': embed_time,
            'method': 'baseline'
        }
    
    def test_compressed_direct(self, documents: List[str]) -> Dict:
        """Test method 1: Store compressed vectors directly"""
        print("\n2. METHOD 1: Compressed Vectors (No Re-embedding)")
        print("-" * 40)
        
        start_time = time.time()
        embeddings = []
        total_size = 0
        
        for doc in documents:
            # Compress first
            compressed = self.compress_text(doc, ratio=0.37)
            
            # Embed compressed version directly
            embedding = self.create_mock_embedding(compressed)
            embeddings.append(embedding)
            
            # Store compressed text + embedding
            total_size += len(compressed) + embedding.nbytes
        
        embed_time = time.time() - start_time
        compression_ratio = sum(len(d) for d in documents) / total_size
        
        print(f"   Storage size: {total_size:,} bytes")
        print(f"   Compression ratio: {compression_ratio:.2f}x")
        print(f"   Embedding time: {embed_time:.3f}s")
        print(f"   Vectors: {len(embeddings)} x {embeddings[0].shape[0]}D")
        
        return {
            'embeddings': np.array(embeddings),
            'size': total_size,
            'time': embed_time,
            'compression_ratio': compression_ratio,
            'method': 'compressed_direct'
        }
    
    def test_meta_embedding(self, documents: List[str]) -> Dict:
        """Test method 2: Compressed + embedded (meta-embedding)"""
        print("\n3. METHOD 2: Meta-Embeddings (Compressed+Embedded)")
        print("-" * 40)
        
        start_time = time.time()
        embeddings = []
        total_size = 0
        
        for doc in documents:
            # Get original embedding
            original_embedding = self.create_mock_embedding(doc)
            
            # Compress document
            compressed = self.compress_text(doc, ratio=0.37)
            
            # Get compressed embedding
            compressed_embedding = self.create_mock_embedding(compressed)
            
            # Create meta-embedding (combine both)
            meta_embedding = np.concatenate([
                original_embedding * 0.7,  # 70% weight on original
                compressed_embedding * 0.3  # 30% weight on compressed
            ])
            
            # Normalize
            meta_embedding = meta_embedding / np.linalg.norm(meta_embedding)
            
            embeddings.append(meta_embedding[:768])  # Keep same dimension
            
            # Store compressed text + meta-embedding
            total_size += len(compressed) + meta_embedding[:768].nbytes
        
        embed_time = time.time() - start_time
        compression_ratio = sum(len(d) for d in documents) / total_size
        
        print(f"   Storage size: {total_size:,} bytes")
        print(f"   Compression ratio: {compression_ratio:.2f}x")
        print(f"   Embedding time: {embed_time:.3f}s")
        print(f"   Vectors: {len(embeddings)} x {embeddings[0].shape[0]}D")
        
        return {
            'embeddings': np.array(embeddings),
            'size': total_size,
            'time': embed_time,
            'compression_ratio': compression_ratio,
            'method': 'meta_embedding'
        }
    
    def evaluate_retrieval(self, 
                          test_embeddings: np.ndarray,
                          baseline_embeddings: np.ndarray,
                          queries: List[str]) -> TestResult:
        """Evaluate retrieval accuracy against baseline"""
        
        # Create query embeddings using baseline method
        query_embeddings = np.array([
            self.create_mock_embedding(q) for q in queries
        ])
        
        # Calculate similarities
        baseline_sims = cosine_similarity(query_embeddings, baseline_embeddings)
        test_sims = cosine_similarity(query_embeddings, test_embeddings)
        
        # Get rankings
        baseline_ranks = np.argsort(-baseline_sims, axis=1)
        test_ranks = np.argsort(-test_sims, axis=1)
        
        # Calculate metrics
        top1_correct = 0
        top5_correct = 0
        total_rank_diff = 0
        
        for i in range(len(queries)):
            # Check if top-1 matches
            if test_ranks[i, 0] == baseline_ranks[i, 0]:
                top1_correct += 1
            
            # Check if baseline top-1 is in test top-5
            if baseline_ranks[i, 0] in test_ranks[i, :5]:
                top5_correct += 1
            
            # Calculate rank difference
            baseline_top = baseline_ranks[i, 0]
            test_rank = np.where(test_ranks[i] == baseline_top)[0][0]
            total_rank_diff += test_rank
        
        top1_accuracy = top1_correct / len(queries)
        top5_accuracy = top5_correct / len(queries)
        mean_rank = total_rank_diff / len(queries)
        
        # Overall accuracy (cosine similarity correlation)
        overall_accuracy = np.corrcoef(
            baseline_sims.flatten(), 
            test_sims.flatten()
        )[0, 1]
        
        return {
            'top1_accuracy': top1_accuracy,
            'top5_accuracy': top5_accuracy,
            'mean_rank': mean_rank,
            'overall_accuracy': overall_accuracy
        }


def create_test_documents() -> List[str]:
    """Create test documents for ablation study"""
    return [
        """
def process_data(input_list):
    '''Process input data with validation'''
    if not input_list:
        return []
    
    results = []
    for item in input_list:
        if validate_item(item):
            processed = transform(item)
            results.append(processed)
    
    return results
""",
        """
class DataProcessor:
    def __init__(self, config):
        self.config = config
        self.cache = {}
    
    def process(self, data):
        if data in self.cache:
            return self.cache[data]
        
        result = self._compute(data)
        self.cache[data] = result
        return result
    
    def _compute(self, data):
        # Complex computation
        return data * 2
""",
        """
async def fetch_and_process(url):
    '''Fetch data from URL and process'''
    try:
        response = await http_client.get(url)
        data = response.json()
        
        processed = []
        for item in data['items']:
            result = await process_item(item)
            processed.append(result)
        
        return processed
    except Exception as e:
        logger.error(f"Failed to process {url}: {e}")
        return []
""",
        """
def optimize_performance(data_list):
    '''Optimize processing performance'''
    # Sort data for better cache locality
    sorted_data = sorted(data_list, key=lambda x: x.priority)
    
    # Process in batches
    batch_size = 100
    results = []
    
    for i in range(0, len(sorted_data), batch_size):
        batch = sorted_data[i:i+batch_size]
        batch_results = parallel_process(batch)
        results.extend(batch_results)
    
    return results
""",
        """
@decorator
def complex_algorithm(input_data, parameters):
    '''Complex algorithm implementation'''
    # Phase 1: Preprocessing
    preprocessed = preprocess(input_data)
    
    # Phase 2: Core computation
    intermediate = compute_core(preprocessed, parameters)
    
    # Phase 3: Postprocessing
    final_result = postprocess(intermediate)
    
    return final_result
"""
    ]


def create_test_queries() -> List[str]:
    """Create test queries for retrieval evaluation"""
    return [
        "process data validation",
        "cache implementation",
        "async fetch",
        "performance optimization",
        "algorithm phases"
    ]


def main():
    """Run ablation study"""
    print("🧪 EMBEDDING ABLATION TEST")
    print("=" * 60)
    
    # Initialize
    ablation = EmbeddingAblation()
    documents = create_test_documents()
    queries = create_test_queries()
    
    print(f"\n📊 Test Setup:")
    print(f"   Documents: {len(documents)}")
    print(f"   Queries: {len(queries)}")
    print(f"   Total text size: {sum(len(d) for d in documents):,} bytes")
    
    # Run tests
    results = []
    
    # 1. Baseline
    baseline = ablation.test_baseline_uncompressed(documents)
    
    # 2. Compressed Direct
    compressed = ablation.test_compressed_direct(documents)
    
    # 3. Meta-Embedding
    meta = ablation.test_meta_embedding(documents)
    
    # Evaluate retrieval accuracy
    print("\n" + "=" * 60)
    print("📈 RETRIEVAL ACCURACY EVALUATION")
    print("=" * 60)
    
    # Evaluate compressed direct
    compressed_metrics = ablation.evaluate_retrieval(
        compressed['embeddings'],
        baseline['embeddings'],
        queries
    )
    
    # Evaluate meta-embedding
    meta_metrics = ablation.evaluate_retrieval(
        meta['embeddings'],
        baseline['embeddings'],
        queries
    )
    
    # Results summary
    print("\n" + "=" * 60)
    print("📊 RESULTS SUMMARY")
    print("=" * 60)
    
    print("\n| Method | Storage | Compression | Top-1 Acc | Top-5 Acc | Mean Rank | Correlation |")
    print("|--------|---------|-------------|-----------|-----------|-----------|-------------|")
    
    # Baseline
    print(f"| Baseline | {baseline['size']:,} B | 1.0x | 100% | 100% | 0.0 | 1.000 |")
    
    # Compressed Direct
    print(f"| Compressed Direct | {compressed['size']:,} B | {compressed['compression_ratio']:.1f}x | "
          f"{compressed_metrics['top1_accuracy']*100:.0f}% | "
          f"{compressed_metrics['top5_accuracy']*100:.0f}% | "
          f"{compressed_metrics['mean_rank']:.1f} | "
          f"{compressed_metrics['overall_accuracy']:.3f} |")
    
    # Meta-Embedding
    print(f"| Meta-Embedding | {meta['size']:,} B | {meta['compression_ratio']:.1f}x | "
          f"{meta_metrics['top1_accuracy']*100:.0f}% | "
          f"{meta_metrics['top5_accuracy']*100:.0f}% | "
          f"{meta_metrics['mean_rank']:.1f} | "
          f"{meta_metrics['overall_accuracy']:.3f} |")
    
    print("\n" + "=" * 60)
    print("🎯 KEY FINDINGS")
    print("=" * 60)
    
    # Analyze results
    if compressed_metrics['overall_accuracy'] > 0.85:
        print("✅ Compressed Direct: Good accuracy (>85% correlation)")
    else:
        print("⚠️ Compressed Direct: Accuracy degradation detected")
    
    if meta_metrics['overall_accuracy'] > compressed_metrics['overall_accuracy']:
        improvement = (meta_metrics['overall_accuracy'] - compressed_metrics['overall_accuracy']) * 100
        print(f"✅ Meta-Embedding: {improvement:.1f}% better than direct compression")
    else:
        print("⚠️ Meta-Embedding: No improvement over direct compression")
    
    # Storage efficiency
    baseline_storage = baseline['size']
    compressed_savings = (1 - compressed['size']/baseline_storage) * 100
    meta_savings = (1 - meta['size']/baseline_storage) * 100
    
    print(f"\n💾 Storage Savings:")
    print(f"   Compressed Direct: {compressed_savings:.1f}% reduction")
    print(f"   Meta-Embedding: {meta_savings:.1f}% reduction")
    
    # Recommendations
    print(f"\n📌 RECOMMENDATION:")
    if meta_metrics['overall_accuracy'] > 0.90 and meta_metrics['top5_accuracy'] > 0.80:
        print("   Use Meta-Embedding for best quality/compression balance")
        print("   - Maintains high retrieval accuracy")
        print("   - Significant storage savings")
    elif compressed_metrics['overall_accuracy'] > 0.85:
        print("   Use Compressed Direct for maximum efficiency")
        print("   - Acceptable accuracy loss")
        print("   - Maximum storage savings")
    else:
        print("   Consider keeping uncompressed embeddings")
        print("   - Compression hurts retrieval too much")
    
    return compressed_metrics, meta_metrics


if __name__ == "__main__":
    compressed_metrics, meta_metrics = main()
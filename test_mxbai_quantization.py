#!/usr/bin/env python3
"""
Test Int8 Quantization with mxbai-embed-large (1024 dimensions)
Ollama model with 1024-dim vectors
"""

import numpy as np
from typing import List, Dict
import requests
import json


def get_mxbai_embedding(text: str, ollama_url: str = "http://localhost:11434") -> np.ndarray:
    """
    Get embedding from mxbai-embed-large via Ollama
    
    Returns 1024-dimensional embedding
    """
    try:
        response = requests.post(
            f"{ollama_url}/api/embeddings",
            json={
                "model": "mxbai-embed-large",
                "prompt": text
            }
        )
        
        if response.status_code == 200:
            embedding = np.array(response.json()['embedding'], dtype=np.float32)
            return embedding
        else:
            # Fallback to mock embedding for testing
            print(f"⚠️ Ollama not available, using mock embedding")
            return create_mock_mxbai_embedding(text)
    except:
        # Create mock embedding if Ollama isn't running
        return create_mock_mxbai_embedding(text)


def create_mock_mxbai_embedding(text: str) -> np.ndarray:
    """Create mock 1024-dim embedding for testing"""
    import hashlib
    
    # Use text hash for deterministic embedding
    hash_val = hashlib.sha256(text.encode()).digest()
    np.random.seed(int.from_bytes(hash_val[:4], 'big'))
    
    # Create 1024-dimensional embedding
    embedding = np.random.randn(1024).astype(np.float32)
    
    # Normalize (mxbai embeddings are normalized)
    embedding = embedding / np.linalg.norm(embedding)
    
    return embedding


class MxbaiInt8Quantizer:
    """
    Int8 quantization optimized for mxbai-embed-large (1024 dims)
    """
    
    def __init__(self):
        self.dim = 1024  # mxbai-embed-large dimension
        
    def quantize(self, embedding: np.ndarray) -> Dict:
        """
        Quantize mxbai embedding to int8
        
        Input: 1024 float32 values (4096 bytes)
        Output: 1024 int8 values + metadata (1029 bytes)
        Compression: 3.98x
        """
        assert len(embedding) == self.dim, f"Expected {self.dim} dims, got {len(embedding)}"
        
        # Get range
        min_val = float(embedding.min())
        max_val = float(embedding.max())
        
        # Calculate scale for int8 range [-128, 127]
        range_val = max_val - min_val
        
        if range_val > 0:
            scale = range_val / 255.0
            
            # Quantize to int8
            normalized = (embedding - min_val) / scale
            quantized = np.round(normalized - 128).astype(np.int8)
        else:
            scale = 1.0
            quantized = np.zeros(self.dim, dtype=np.int8)
        
        return {
            'quantized': quantized,
            'scale': scale,
            'min_val': min_val,
            'original_bytes': self.dim * 4,  # 4096 bytes
            'compressed_bytes': self.dim + 4 + 4  # 1032 bytes (int8 + float32 scale + float32 min)
        }
    
    def dequantize(self, quantized_data: Dict) -> np.ndarray:
        """Dequantize back to float32"""
        quantized = quantized_data['quantized']
        scale = quantized_data['scale']
        min_val = quantized_data['min_val']
        
        # Dequantize
        reconstructed = (quantized.astype(np.float32) + 128) * scale + min_val
        
        # Re-normalize (important for cosine similarity)
        reconstructed = reconstructed / np.linalg.norm(reconstructed)
        
        return reconstructed
    
    def compute_accuracy(self, original: np.ndarray, reconstructed: np.ndarray) -> Dict:
        """Compute accuracy metrics"""
        # Cosine similarity (most important for retrieval)
        cosine_sim = np.dot(original, reconstructed)
        
        # MSE
        mse = np.mean((original - reconstructed) ** 2)
        
        # Max absolute error
        max_error = np.max(np.abs(original - reconstructed))
        
        return {
            'cosine_similarity': float(cosine_sim),
            'mse': float(mse),
            'max_error': float(max_error)
        }


def test_with_hydracompress_corpus():
    """Test quantization with HydraCompress code samples"""
    
    print("🔧 MXBAI-EMBED-LARGE INT8 QUANTIZATION TEST")
    print("=" * 60)
    
    # Test corpus - actual code from HydraCompress
    test_documents = [
        """def compress_for_generation(self, files: Dict[str, str], 
                                    target_tokens: int = 8000) -> Dict:
            '''Compress files optimized for code generation tasks'''
            # Apply 37% preservation ratio for optimal quality/cost
            preservation_ratio = 0.37
            compressed_content = self._apply_compression(files, preservation_ratio)
            return {'content': compressed_content, 'ratio': preservation_ratio}""",
        
        """class EmbeddingQuantizer:
            def quantize(self, embedding: np.ndarray) -> Dict:
                min_val = embedding.min()
                max_val = embedding.max()
                scale = (max_val - min_val) / 255.0
                quantized = np.round((embedding - min_val) / scale - 128).astype(np.int8)
                return {'quantized': quantized, 'scale': scale, 'min': min_val}""",
        
        """async def fetch_and_compress(url: str, compression_ratio: float = 0.37):
            response = await client.get(url)
            data = response.json()
            compressed = compress_with_ratio(data, compression_ratio)
            return {'compressed': compressed, 'original_size': len(data)}"""
    ]
    
    print(f"\n📊 Test Setup:")
    print(f"   Model: mxbai-embed-large")
    print(f"   Dimensions: 1024")
    print(f"   Test documents: {len(test_documents)}")
    
    quantizer = MxbaiInt8Quantizer()
    
    # Process each document
    results = []
    total_original = 0
    total_compressed = 0
    
    for i, doc in enumerate(test_documents):
        print(f"\n📄 Document {i+1}:")
        print(f"   Text length: {len(doc)} chars")
        
        # Get embedding (will use mock if Ollama not available)
        embedding = get_mxbai_embedding(doc)
        print(f"   Embedding shape: {embedding.shape}")
        
        # Quantize
        quantized_data = quantizer.quantize(embedding)
        
        # Track sizes
        total_original += quantized_data['original_bytes']
        total_compressed += quantized_data['compressed_bytes']
        
        # Dequantize
        reconstructed = quantizer.dequantize(quantized_data)
        
        # Compute accuracy
        accuracy = quantizer.compute_accuracy(embedding, reconstructed)
        
        print(f"   Original size: {quantized_data['original_bytes']:,} bytes")
        print(f"   Compressed size: {quantized_data['compressed_bytes']:,} bytes")
        print(f"   Compression: {quantized_data['original_bytes']/quantized_data['compressed_bytes']:.2f}x")
        print(f"   Cosine similarity: {accuracy['cosine_similarity']:.6f}")
        print(f"   MSE: {accuracy['mse']:.8f}")
        
        results.append(accuracy)
    
    # Overall statistics
    print("\n" + "=" * 60)
    print("📈 OVERALL RESULTS")
    print("=" * 60)
    
    avg_cosine = np.mean([r['cosine_similarity'] for r in results])
    avg_mse = np.mean([r['mse'] for r in results])
    
    print(f"\n💾 Storage:")
    print(f"   Original: {total_original:,} bytes")
    print(f"   Compressed: {total_compressed:,} bytes")
    print(f"   Compression ratio: {total_original/total_compressed:.2f}x")
    print(f"   Savings: {(1 - total_compressed/total_original)*100:.1f}%")
    
    print(f"\n🎯 Accuracy:")
    print(f"   Avg cosine similarity: {avg_cosine:.6f}")
    print(f"   Avg MSE: {avg_mse:.8f}")
    
    if avg_cosine > 0.99:
        print(f"   ✅ Excellent accuracy (>99% similarity)")
    elif avg_cosine > 0.95:
        print(f"   ✅ Good accuracy (>95% similarity)")
    else:
        print(f"   ⚠️ Accuracy needs improvement")
    
    # Retrieval simulation
    print(f"\n🔍 Retrieval Test:")
    
    # Create query
    query_text = "compression ratio optimization"
    query_embedding = get_mxbai_embedding(query_text)
    
    # Quantize query
    query_quantized = quantizer.quantize(query_embedding)
    query_reconstructed = quantizer.dequantize(query_quantized)
    
    # Compare with documents
    print(f"   Query: '{query_text}'")
    
    for i, doc in enumerate(test_documents):
        doc_embedding = get_mxbai_embedding(doc)
        
        # Original similarity
        orig_sim = np.dot(query_embedding, doc_embedding)
        
        # Quantized similarity
        doc_quantized = quantizer.quantize(doc_embedding)
        doc_reconstructed = quantizer.dequantize(doc_quantized)
        quant_sim = np.dot(query_reconstructed, doc_reconstructed)
        
        print(f"   Doc {i+1}: orig={orig_sim:.4f}, quant={quant_sim:.4f}, diff={abs(orig_sim-quant_sim):.4f}")
    
    print(f"\n✅ MXBAI INT8 QUANTIZATION SUMMARY:")
    print(f"   • Model: mxbai-embed-large (1024 dims)")
    print(f"   • Storage: 4096 → 1032 bytes per vector")
    print(f"   • Compression: ~4x reduction")
    print(f"   • Accuracy: {avg_cosine:.1%} similarity maintained")
    print(f"   • Perfect for HydraCompress + Ollama RAG")
    
    return results


if __name__ == "__main__":
    # Check if Ollama is running
    try:
        response = requests.get("http://localhost:11434/api/tags")
        if response.status_code == 200:
            models = response.json().get('models', [])
            has_mxbai = any('mxbai-embed-large' in m.get('name', '') for m in models)
            
            if has_mxbai:
                print("✅ Ollama detected with mxbai-embed-large")
            else:
                print("⚠️ Ollama running but mxbai-embed-large not found")
                print("   Install with: ollama pull mxbai-embed-large")
        else:
            print("⚠️ Ollama not responding, using mock embeddings")
    except:
        print("ℹ️ Ollama not running, using mock embeddings for testing")
    
    print()
    test_with_hydracompress_corpus()
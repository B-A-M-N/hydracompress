"""
Context Amplification Framework with Multi-Tier Storage
Integrates the multi-tier storage system for massive performance gains
"""

import asyncio
import hashlib
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import numpy as np

from .context_amplification_framework import ContextAmplificationFramework, AmplifiedContext
from .multi_tier_storage import MultiTierStorage, OptimizedCompressionPipeline, CompressionBlock

class StorageOptimizedAmplification(ContextAmplificationFramework):
    """
    Enhanced context amplification with multi-tier storage optimization
    """
    
    def __init__(self, storage_config: Dict[str, Any] = None):
        super().__init__()
        
        # Initialize multi-tier storage
        if storage_config is None:
            from .multi_tier_storage import get_default_config
            storage_config = get_default_config()
        
        self.storage = MultiTierStorage(storage_config)
        self.pipeline = None
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'redis_hits': 0,
            'sqlite_hits': 0,
            'postgres_hits': 0,
            'new_compressions': 0
        }
    
    async def initialize(self):
        """Initialize storage systems"""
        await self.storage.initialize()
        self.pipeline = OptimizedCompressionPipeline(self.storage)
        print("✅ Storage-optimized amplification ready")
    
    async def amplify_context(self, query: str, files: Dict[str, str]) -> AmplifiedContext:
        """
        Amplify context with multi-tier storage optimization
        """
        if not self.pipeline:
            await self.initialize()
        
        print(f"\n🚀 STORAGE-OPTIMIZED CONTEXT AMPLIFICATION")
        print("=" * 60)
        print(f"Files: {len(files)}")
        print(f"Query: {query[:100]}...")
        
        start_time = time.time()
        
        # Phase 1: Check cache for existing compressions
        cached_blocks = await self._retrieve_cached_blocks(files)
        new_files = {k: v for k, v in files.items() if k not in cached_blocks}
        
        print(f"\n📊 Cache Status:")
        print(f"  ✅ Cached: {len(cached_blocks)} files")
        print(f"  🆕 New: {len(new_files)} files")
        
        # Phase 2: Find similar blocks for new files
        similar_patterns = await self._find_similar_patterns(new_files)
        
        # Phase 3: Get hot patterns from storage
        hot_patterns = await self.storage.get_hot_patterns(limit=100)
        print(f"  🔥 Hot patterns: {len(hot_patterns)}")
        
        # Phase 4: Compress new files using the actual compression framework
        new_blocks = {}
        
        # First apply standard compression to all new files
        if new_files:
            # Use parent class compression which has the actual logic
            temp_result = await super().amplify_context(query, new_files)
            
            # Convert compressed blocks to storage format
            for block in temp_result.content_blocks:
                block_id = block['id']
                compressed_content = block['compressed']
                
                # Find the original content for this block
                original_content = None
                for file_id, content in new_files.items():
                    if file_id == block_id or block_id in file_id:
                        original_content = content
                        break
                
                if not original_content:
                    # Use compressed content as fallback
                    original_content = compressed_content
                
                # Create storage block with compression info
                block_obj = CompressionBlock(
                    block_id=hashlib.md5(original_content.encode()).hexdigest(),
                    content=original_content,
                    compressed=compressed_content,
                    patterns=similar_patterns.get(block_id, {}),
                    embedding=self._generate_embedding(original_content),
                    compression_ratio=block['compression_ratio'],
                    timestamp=time.time()
                )
                
                # Store for future use
                await self.storage.store_block(block_obj)
                new_blocks[block_id] = block_obj
                self.cache_stats['new_compressions'] += 1
        
        # Phase 5: Combine all blocks
        all_blocks = {**cached_blocks, **new_blocks}
        
        # Phase 6: Use the compression results from parent class
        if new_files:
            # We already have the compressed result from parent class
            return temp_result
        
        # For cached-only results, build from blocks
        content_blocks = []
        total_original = 0
        total_compressed = 0
        
        for file_id, block in all_blocks.items():
            if isinstance(block, CompressionBlock):
                compressed_content = block.compressed
                original_size = len(block.content) if block.content else len(compressed_content) * block.compression_ratio
            else:
                # Legacy format
                compressed_content = block.get('compressed', '')
                original_size = block.get('original_size', len(compressed_content))
            
            content_blocks.append({
                'id': file_id,
                'compressed': compressed_content,
                'compression_level': 'cached' if file_id in cached_blocks else 'new',
                'original_size': int(original_size),
                'final_size': len(compressed_content),
                'compression_ratio': original_size / len(compressed_content) if compressed_content else 1
            })
            
            total_original += original_size
            total_compressed += len(compressed_content)
        
        # Calculate performance metrics
        elapsed = time.time() - start_time
        amplification = total_original / total_compressed if total_compressed > 0 else 1
        
        print(f"\n✨ AMPLIFICATION COMPLETE:")
        print(f"  Original: {total_original:,} chars")
        print(f"  Compressed: {total_compressed:,} chars")
        print(f"  Amplification: {amplification:.1f}x")
        print(f"  Time: {elapsed:.2f}s")
        print(f"  Throughput: {total_original/elapsed:,.0f} chars/sec")
        
        # Show cache performance
        total_requests = self.cache_stats['hits'] + self.cache_stats['misses']
        if total_requests > 0:
            hit_rate = (self.cache_stats['hits'] / total_requests) * 100
            print(f"\n📈 Cache Performance:")
            print(f"  Hit rate: {hit_rate:.1f}%")
            print(f"  Redis hits: {self.cache_stats['redis_hits']}")
            print(f"  SQLite hits: {self.cache_stats['sqlite_hits']}")
            print(f"  New compressions: {self.cache_stats['new_compressions']}")
        
        # Build result
        result = AmplifiedContext(
            original_size=total_original,
            amplified_size=total_compressed,
            amplification_factor=amplification,
            content_blocks=content_blocks,
            deduplication_map={},
            compression_stats={
                'time_seconds': elapsed,
                'cache_hits': self.cache_stats['hits'],
                'new_compressions': self.cache_stats['new_compressions'],
                'throughput_chars_per_sec': total_original/elapsed
            },
            recovery_proof={'storage_backed': True}
        )
        
        # Optimize storage in background
        asyncio.create_task(self._background_optimize())
        
        return result
    
    async def _retrieve_cached_blocks(self, files: Dict[str, str]) -> Dict[str, Any]:
        """Retrieve cached compressions for files"""
        cached = {}
        
        for file_id, content in files.items():
            # Generate block ID from content
            block_id = hashlib.md5(content.encode()).hexdigest()
            
            # Try to retrieve from storage
            block = await self.storage.retrieve_block(block_id)
            if block:
                cached[file_id] = block
                self.cache_stats['hits'] += 1
                
                # Track which tier served it
                if 'Redis hit' in str(block):
                    self.cache_stats['redis_hits'] += 1
                elif 'SQLite hit' in str(block):
                    self.cache_stats['sqlite_hits'] += 1
                else:
                    self.cache_stats['postgres_hits'] += 1
            else:
                self.cache_stats['misses'] += 1
        
        return cached
    
    async def _find_similar_patterns(self, files: Dict[str, str]) -> Dict[str, Dict[str, str]]:
        """Find similar patterns from existing compressions"""
        similar_patterns = {}
        
        if not self.storage.chroma_client:
            return similar_patterns
        
        for file_id, content in files.items():
            # Generate embedding
            embedding = self._generate_embedding(content)
            
            # Find similar blocks
            similar_ids = await self.storage.find_similar_blocks(embedding, threshold=0.85)
            
            if similar_ids:
                # Get patterns from similar blocks
                patterns = {}
                for similar_id in similar_ids[:3]:  # Use top 3
                    block = await self.storage.retrieve_block(similar_id)
                    if block and hasattr(block, 'patterns'):
                        patterns.update(block.patterns)
                
                if patterns:
                    similar_patterns[file_id] = patterns
                    print(f"  ♻️ Found {len(patterns)} reusable patterns for {file_id[:20]}")
        
        return similar_patterns
    
    def _generate_embedding(self, content: str) -> np.ndarray:
        """Generate embedding for content"""
        # Simplified - in production use mxbai-embed-large
        np.random.seed(hash(content) % (2**32))
        return np.random.randn(1024)
    
    async def _background_optimize(self):
        """Background storage optimization"""
        await asyncio.sleep(60)  # Wait a minute before optimizing
        try:
            await self.storage.optimize_storage()
            print("✅ Background storage optimization complete")
        except Exception as e:
            print(f"⚠️ Background optimization failed: {e}")
    
    async def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        storage_stats = await self.storage.get_storage_stats()
        
        return {
            'cache_performance': self.cache_stats,
            'storage_stats': storage_stats,
            'compression_metrics': {
                'total_compressions': self.cache_stats['new_compressions'],
                'cache_hit_rate': (self.cache_stats['hits'] / max(1, self.cache_stats['hits'] + self.cache_stats['misses'])) * 100,
                'avg_amplification': await self._get_avg_amplification()
            }
        }
    
    async def _get_avg_amplification(self) -> float:
        """Get average amplification ratio from storage"""
        if self.storage.postgres_conn:
            try:
                avg = await self.storage.postgres_conn.fetchval(
                    'SELECT AVG(compression_ratio) FROM blocks'
                )
                return avg or 1.0
            except:
                pass
        
        # Fallback to SQLite
        try:
            cursor = self.storage.sqlite_conn.cursor()
            result = cursor.execute('SELECT AVG(compression_ratio) FROM cache').fetchone()
            return result[0] if result[0] else 1.0
        except:
            return 1.0


async def benchmark_storage_optimization():
    """Benchmark the performance improvement with storage optimization"""
    print("🏁 BENCHMARKING STORAGE OPTIMIZATION")
    print("=" * 70)
    
    # Create test files
    test_files = {}
    for i in range(100):
        test_files[f'file_{i:03d}.py'] = f"""
# File {i}
import os
import sys

class TestClass{i}:
    def __init__(self):
        self.data = "test_data_{i}" * 10
    
    def process(self):
        results = []
        for j in range(10):
            results.append(self.transform(j))
        return results
    
    def transform(self, value):
        return value * {i}

def main():
    obj = TestClass{i}()
    return obj.process()
"""
    
    # Test 1: Without storage optimization (standard)
    print("\n📊 Test 1: Standard Amplification (no caching)")
    standard = ContextAmplificationFramework()
    
    start = time.time()
    result1 = await standard.amplify_context("test query", test_files)
    time1 = time.time() - start
    
    print(f"  Time: {time1:.2f}s")
    print(f"  Throughput: {result1.original_size/time1:,.0f} chars/sec")
    
    # Test 2: With storage optimization (first run - cache miss)
    print("\n📊 Test 2: Storage-Optimized (first run - cache building)")
    optimized = StorageOptimizedAmplification()
    await optimized.initialize()
    
    start = time.time()
    result2 = await optimized.amplify_context("test query", test_files)
    time2 = time.time() - start
    
    print(f"  Time: {time2:.2f}s")
    print(f"  Throughput: {result2.original_size/time2:,.0f} chars/sec")
    
    # Test 3: With storage optimization (second run - cache hit)
    print("\n📊 Test 3: Storage-Optimized (second run - cache hits)")
    
    start = time.time()
    result3 = await optimized.amplify_context("test query", test_files)
    time3 = time.time() - start
    
    print(f"  Time: {time3:.2f}s")
    print(f"  Throughput: {result3.original_size/time3:,.0f} chars/sec")
    
    # Results
    print("\n🏆 RESULTS:")
    print(f"  Standard: {time1:.2f}s")
    print(f"  Optimized (cold): {time2:.2f}s")
    print(f"  Optimized (warm): {time3:.2f}s")
    print(f"  Speedup (warm vs standard): {time1/time3:.1f}x")
    
    # Get performance stats
    stats = await optimized.get_performance_stats()
    print("\n📈 Performance Stats:")
    print(f"  Cache hit rate: {stats['cache_performance']['hits']}/{stats['cache_performance']['hits'] + stats['cache_performance']['misses']}")
    print(f"  Redis hits: {stats['cache_performance']['redis_hits']}")
    print(f"  New compressions: {stats['cache_performance']['new_compressions']}")
    
    # Cleanup
    await optimized.storage.close()
    print("\n✅ Benchmark complete!")


if __name__ == "__main__":
    asyncio.run(benchmark_storage_optimization())
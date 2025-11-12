#!/usr/bin/env python3
"""
Test that storage-optimized amplification is properly integrated
"""

import asyncio
import time
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_storage_integration():
    """Test the integrated storage-optimized amplification"""
    
    print("🧪 TESTING STORAGE-OPTIMIZED INTEGRATION")
    print("=" * 70)
    
    # Create test files
    test_files = {}
    for i in range(50):
        test_files[f'file_{i:03d}.py'] = f"""
# File {i}
import os
import sys

class Component{i}:
    def __init__(self):
        self.id = {i}
        self.data = "pattern_{i % 10}" * 20  # Reusable patterns
    
    def process(self):
        return self.data * {i}
"""
    
    # Test 1: Import and initialize
    print("\n📦 Test 1: Import and Initialize")
    try:
        from core.amplification_with_storage import StorageOptimizedAmplification
        amplifier = StorageOptimizedAmplification()
        await amplifier.initialize()
        print("   ✅ Storage-optimized amplification initialized")
    except ImportError as e:
        print(f"   ❌ Import failed: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Initialization failed: {e}")
        return False
    
    # Test 2: First compression (cold cache)
    print("\n📦 Test 2: First Compression (Cold Cache)")
    start = time.time()
    result1 = await amplifier.amplify_context("test query", test_files)
    time1 = time.time() - start
    
    print(f"   Time: {time1:.2f}s")
    print(f"   Compression: {result1.amplification_factor:.1f}x")
    print(f"   Blocks: {len(result1.content_blocks)}")
    
    # Test 3: Second compression (warm cache)
    print("\n📦 Test 3: Second Compression (Warm Cache)")
    start = time.time()
    result2 = await amplifier.amplify_context("test query", test_files)
    time2 = time.time() - start
    
    print(f"   Time: {time2:.2f}s")
    print(f"   Speedup: {time1/time2:.1f}x")
    
    # Test 4: Check cache stats
    print("\n📊 Test 4: Cache Performance")
    stats = await amplifier.get_performance_stats()
    cache_stats = stats['cache_performance']
    
    print(f"   Total hits: {cache_stats['hits']}")
    print(f"   Total misses: {cache_stats['misses']}")
    print(f"   Redis hits: {cache_stats['redis_hits']}")
    print(f"   SQLite hits: {cache_stats['sqlite_hits']}")
    
    if cache_stats['hits'] > 0:
        hit_rate = (cache_stats['hits'] / (cache_stats['hits'] + cache_stats['misses'])) * 100
        print(f"   Hit rate: {hit_rate:.1f}%")
    
    # Test 5: Verify integration with standalone_app
    print("\n📦 Test 5: Verify Standalone App Integration")
    try:
        # Check if standalone_app can import the storage version
        import standalone_app
        content = open('standalone_app.py').read()
        if 'amplification_with_storage' in content:
            print("   ✅ Standalone app uses storage-optimized version")
        else:
            print("   ⚠️ Standalone app not using storage version")
    except Exception as e:
        print(f"   ❌ Error checking integration: {e}")
    
    # Cleanup
    await amplifier.storage.close()
    
    print("\n" + "=" * 70)
    print("✅ STORAGE INTEGRATION TEST COMPLETE")
    
    return True

if __name__ == "__main__":
    success = asyncio.run(test_storage_integration())
    if not success:
        print("\n❌ Storage integration test failed")
        sys.exit(1)
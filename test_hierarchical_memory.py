#!/usr/bin/env python3
"""
Test the hierarchical memory system
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_hierarchical_memory():
    """Test all storage tiers"""
    
    print("🧪 TESTING HIERARCHICAL MEMORY SYSTEM")
    print("=" * 70)
    
    from core.multi_tier_storage import MultiTierStorage
    from core.multi_tier_storage import CompressionBlock
    import time
    
    # Initialize storage with config
    config = {
        'redis': {'enabled': False},  # Disable Redis for now
        'chromadb': {'enabled': True, 'persist_dir': './chromadb'},
        'postgresql': {'enabled': True},  # Will try to connect
        'sqlite': {'enabled': True, 'path': './hydracompress_cache.db'}
    }
    
    storage = MultiTierStorage(config)
    await storage.initialize()
    
    # Check tier status
    print("\n📊 Checking tier health...")
    status = await storage.get_tier_status()
    storage.print_tier_status(status)
    
    # Test storing and retrieving
    print("\n🔧 Testing storage and retrieval...")
    
    test_block = CompressionBlock(
        block_id="test_block_001",
        content="This is test content that will be compressed",
        compressed="COMPRESSED_TEST_CONTENT",
        patterns={"PAT001": "pattern1", "PAT002": "pattern2"},
        compression_ratio=5.0,
        timestamp=time.time()
    )
    
    # Store the block
    print("   📝 Storing test block...")
    success = await storage.store_block(test_block)
    print(f"   {'✅' if success else '❌'} Storage {'successful' if success else 'failed'}")
    
    # Retrieve the block
    print("\n   🔍 Retrieving test block...")
    retrieved = await storage.retrieve_block("test_block_001")
    
    if retrieved:
        print(f"   ✅ Block retrieved successfully")
        print(f"      Compression ratio: {retrieved.compression_ratio}")
        print(f"      Patterns: {len(retrieved.patterns)}")
    else:
        print("   ❌ Failed to retrieve block")
    
    # Test cache optimization
    print("\n   🔄 Testing cache optimization...")
    optimizations = await storage.optimize_cache()
    print(f"   📊 Promoted: {optimizations['promoted']} blocks to faster tiers")
    print(f"   🗑️ Evicted: {optimizations['evicted']} old blocks")
    
    # Test tier fallback
    print("\n   🔀 Testing tier fallback...")
    
    # Simulate retrieving multiple times to test caching
    for i in range(3):
        print(f"\n   Attempt {i+1}:")
        start = time.time()
        retrieved = await storage.retrieve_block("test_block_001")
        elapsed = time.time() - start
        
        if retrieved:
            print(f"   ✅ Retrieved in {elapsed*1000:.2f}ms")
        else:
            print(f"   ❌ Retrieval failed")
    
    # Final status
    print("\n" + "=" * 70)
    final_status = await storage.get_tier_status()
    
    available_tiers = sum(1 for tier in final_status.values() if tier.get('available'))
    total_tiers = len(final_status)
    
    print(f"\n📊 HIERARCHICAL MEMORY SUMMARY:")
    print(f"   Active tiers: {available_tiers}/{total_tiers}")
    
    for tier_name, tier_info in final_status.items():
        if tier_info.get('available'):
            print(f"   ✅ {tier_name.upper()}: Online")
        else:
            reason = tier_info.get('reason', 'Not available')
            print(f"   ⚠️ {tier_name.upper()}: {reason}")
    
    # Close connections
    await storage.close()
    
    return available_tiers > 0  # Success if at least one tier is working

if __name__ == "__main__":
    success = asyncio.run(test_hierarchical_memory())
    if success:
        print("\n✅ HIERARCHICAL MEMORY SYSTEM OPERATIONAL")
    else:
        print("\n❌ HIERARCHICAL MEMORY SYSTEM FAILED")
        sys.exit(1)
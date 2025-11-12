#!/usr/bin/env python3
"""
Debug why hydracompress.py isn't getting its allocated space
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def debug_allocation():
    """Debug the allocation issue"""
    
    # Create simple test case
    test_files = {
        'hydracompress.py': 'class HydraCompress:\n' + 'x' * 55000,
        'cache.py': 'class Cache:\n' + 'y' * 16000,
    }
    
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    print("🔍 DEBUGGING ALLOCATION ISSUE")
    print("=" * 70)
    
    # Test importance calculation
    print("\n1️⃣ IMPORTANCE CALCULATION:")
    for filename, content in test_files.items():
        importance = framework.get_file_importance_factor(filename, len(content))
        print(f"   {filename}: {importance:.1f}x importance")
    
    # Test weighted allocations
    print("\n2️⃣ WEIGHTED ALLOCATIONS (target: 5000 chars):")
    allocations = framework.calculate_weighted_allocations(test_files, 5000)
    for filename, alloc in allocations.items():
        print(f"   {filename}:")
        print(f"     - Original: {alloc['original_size']} chars")
        print(f"     - Allocated: {alloc['allocated_space']} chars")
        print(f"     - Compression: {alloc['compression_ratio']:.1f}x")
        print(f"     - Importance: {alloc['importance_factor']:.1f}x")
    
    # Test compress_file_intelligently
    print("\n3️⃣ INTELLIGENT COMPRESSION:")
    for filename, content in test_files.items():
        alloc = allocations[filename]
        compressed = framework.compress_file_intelligently(
            content,
            alloc['allocated_space'],
            alloc['compression_ratio']
        )
        print(f"   {filename}:")
        print(f"     - Target size: {alloc['allocated_space']} chars")
        print(f"     - Actual size: {len(compressed)} chars")
        print(f"     - Compression ratio: {alloc['compression_ratio']:.1f}x")
        print(f"     - Preview: {compressed[:100]}...")
    
    # Run full compression
    print("\n4️⃣ FULL COMPRESSION PIPELINE:")
    query = "combine all files"
    result = await framework.amplify_context(query, test_files)
    
    for block in result.content_blocks:
        if 'hydracompress' in block['id']:
            print(f"\n   hydracompress.py final result:")
            print(f"     - Original: {block['original_size']} chars")
            print(f"     - Final: {block['final_size']} chars")
            print(f"     - Allocated: {block.get('allocated_size', 'N/A')} chars")
            print(f"     - Importance: {block.get('importance_factor', 'N/A')}x")
            print(f"     - Content: {block['compressed'][:200]}...")

def main():
    print("🔧 DEBUGGING ALLOCATION ISSUE")
    asyncio.run(debug_allocation())

if __name__ == "__main__":
    main()
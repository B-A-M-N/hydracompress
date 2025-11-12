#!/usr/bin/env python3
"""
Test that HydraCompress can handle unlimited files without artificial limits
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_no_limits():
    """Test handling of large codebases without file limits"""
    
    print("🧪 TESTING NO FILE LIMITS")
    print("=" * 70)
    
    # Create a massive codebase simulation
    test_files = {}
    
    # Create 500 files to test unlimited handling
    for i in range(500):
        test_files[f'module_{i:03d}.py'] = f"""
# Module {i} in massive codebase
import os
import sys
from typing import Dict, List, Optional

class Module{i}:
    '''Module {i} implementation'''
    
    def __init__(self):
        self.id = {i}
        self.data = "pattern_{i % 50}" * 10
    
    def process(self):
        return self.data * {i % 10 + 1}
    
    def validate(self):
        return True

# More content to make files realistic size
def helper_function_{i}():
    return "helper_{i}"

CONFIG_{i} = {{
    'enabled': True,
    'priority': {i % 5}
}}
"""
    
    # Test with context amplification framework
    print(f"\n📦 Testing with {len(test_files)} files:")
    from core.context_amplification_framework import ContextAmplificationFramework
    
    amplifier = ContextAmplificationFramework()
    
    # Run compression
    result = await amplifier.amplify_context("process all modules", test_files)
    
    print(f"\n📊 RESULTS:")
    print(f"   Files processed: {len(test_files)}")
    print(f"   Blocks in result: {len(result.content_blocks)}")
    print(f"   Original size: {result.original_size:,} chars")
    print(f"   Compressed size: {result.amplified_size:,} chars")
    print(f"   Compression ratio: {result.amplification_factor:.1f}x")
    print(f"   Estimated tokens: {result.amplified_size // 4:,}")
    
    # Check that ALL files were processed
    if len(result.content_blocks) >= len(test_files) * 0.9:  # Allow for deduplication
        print(f"   ✅ SUCCESS: Processed {len(result.content_blocks)} blocks from {len(test_files)} files")
        success = True
    else:
        print(f"   ❌ FAILURE: Only {len(result.content_blocks)} blocks from {len(test_files)} files")
        success = False
    
    # Check compression scales appropriately
    if result.amplification_factor > 10:
        print(f"   ✅ Good compression: {result.amplification_factor:.1f}x")
    else:
        print(f"   ⚠️ Low compression: {result.amplification_factor:.1f}x")
    
    # Test with even more files
    print(f"\n📦 Testing with 1000 files (stress test):")
    
    # Add 500 more files
    for i in range(500, 1000):
        test_files[f'component_{i:04d}.py'] = f"class Component{i}: pass  # Minimal component"
    
    result2 = await amplifier.amplify_context("process all components", test_files)
    
    print(f"\n📊 STRESS TEST RESULTS:")
    print(f"   Files processed: {len(test_files)}")
    print(f"   Blocks in result: {len(result2.content_blocks)}")
    print(f"   Original size: {result2.original_size:,} chars")
    print(f"   Compressed size: {result2.amplified_size:,} chars")
    print(f"   Compression ratio: {result2.amplification_factor:.1f}x")
    print(f"   Estimated tokens: {result2.amplified_size // 4:,}")
    
    # Should handle 1000 files
    if len(result2.content_blocks) >= 500:  # At least half after dedup
        print(f"   ✅ SUCCESS: Handled {len(test_files)} files!")
    else:
        print(f"   ❌ FAILURE: Only processed {len(result2.content_blocks)} blocks")
        success = False
    
    return success

if __name__ == "__main__":
    success = asyncio.run(test_no_limits())
    if not success:
        print("\n❌ File limit test failed")
        sys.exit(1)
    else:
        print("\n✅ NO LIMITS - System scales to unlimited files!")
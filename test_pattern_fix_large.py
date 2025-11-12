#!/usr/bin/env python3
"""
Test pattern dictionary fix with many files to trigger moderate compression
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_large_pattern_dict():
    # Create 30 test files to trigger different compression levels
    test_files = {}
    
    # Create files with repeated patterns
    for i in range(30):
        test_files[f'module_{i}.py'] = f'''
import os
import sys
from typing import Dict, List, Optional

class Module{i}:
    """Module {i} implementation"""
    
    def __init__(self):
        self.data = []
        self.cache = {{}}
        self.config = {{"verbose": True}}
        
    def process(self, items: List) -> List:
        results = []
        for item in items:
            result = self.transform(item)
            results.append(result)
        return results
    
    def transform(self, item):
        if self.config.get("verbose"):
            print(f"Processing: {{item}}")
        return item * 2
        
    def validate(self) -> bool:
        if not self.data:
            return False
        if not self.cache:
            return False
        return True
''' * 3  # Make files bigger to trigger compression
    
    compressor = TaskOptimizedCompression()
    
    print("="*60)
    print("TESTING LARGE PATTERN DICTIONARY")
    print("="*60)
    
    # Test with generation task
    result = await compressor.amplify_context('generate a monoscript', test_files)
    
    print(f"\n📊 Compression Statistics:")
    print(f"   Files: {len(test_files)}")
    print(f"   Compression ratio: {result.amplification_factor:.1f}x")
    
    # Check compression stats
    stats = result.compression_stats
    print(f"\n📊 Pattern Statistics:")
    print(f"   Pattern savings: {stats.get('pattern_savings', 0):,} chars")
    
    # Analyze patterns
    import re
    patterns_found = set()
    
    for block in result.content_blocks:
        content = block.get('compressed', '')
        # Look for unexpanded patterns or escaped patterns
        found = re.findall(r'@[A-Z]+\d+|@[A-Za-z_]+\d+|AT_[A-Z]+\d+', content)
        patterns_found.update(found)
    
    print(f"\n🔍 Final Analysis:")
    if patterns_found:
        escaped = [p for p in patterns_found if p.startswith('AT_')]
        unexpanded = [p for p in patterns_found if p.startswith('@')]
        
        print(f"   Escaped patterns: {len(escaped)}")
        print(f"   Unexpanded patterns: {len(unexpanded)}")
        
        if unexpanded:
            print(f"   ❌ PROBLEM: {len(unexpanded)} unexpanded patterns!")
            print(f"      Examples: {list(unexpanded)[:5]}")
        elif escaped:
            print(f"   ⚠️ WARNING: {len(escaped)} escaped patterns (should be expanded)")
            print(f"      Examples: {list(escaped)[:5]}")
        else:
            print(f"   ✅ All patterns properly handled")
    else:
        print(f"   ✅ PERFECT: No patterns in output!")
    
    return len(patterns_found) == 0

if __name__ == "__main__":
    success = asyncio.run(test_large_pattern_dict())
    
    if success:
        print("\n✅ LARGE PATTERN TEST PASSED!")
    else:
        print("\n❌ LARGE PATTERN TEST FAILED!")
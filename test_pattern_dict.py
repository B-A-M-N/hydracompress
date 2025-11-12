#!/usr/bin/env python3
"""
Test that pattern dictionary is properly maintained
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_pattern_dict():
    # Create test files with repeated patterns
    test_files = {}
    
    # File with many repeated patterns
    for i in range(5):
        test_files[f'module_{i}.py'] = f'''
import os
import sys
from typing import Dict, List, Optional

class Module{i}:
    """Module {i} implementation with repeated patterns"""
    
    def __init__(self):
        self.data = []
        self.cache = {{}}
        self.config = {{"verbose": True}}
        
    def process(self, items: List) -> List:
        """Process items with standard algorithm"""
        results = []
        for item in items:
            result = self.transform(item)
            results.append(result)
        return results
    
    def transform(self, item):
        """Apply transformation"""
        if self.config.get("verbose"):
            print(f"Processing: {{item}}")
        return item * 2
        
    def validate(self) -> bool:
        """Validate the module state"""
        if not self.data:
            return False
        if not self.cache:
            return False
        return True
        
    def cleanup(self):
        """Clean up resources"""
        self.data = []
        self.cache = {{}}
        self.config = {{"verbose": True}}
'''
    
    compressor = TaskOptimizedCompression()
    
    print("="*60)
    print("TESTING PATTERN DICTIONARY MAINTENANCE")
    print("="*60)
    
    # Test with generation task
    result = await compressor.amplify_context('generate a monoscript', test_files)
    
    print(f"\n📊 Compression Statistics:")
    print(f"   Files: {len(test_files)}")
    print(f"   Original size: {result.original_size:,} chars")
    print(f"   Compressed size: {result.amplified_size:,} chars")
    print(f"   Compression ratio: {result.amplification_factor:.1f}x")
    
    # Check compression stats
    stats = result.compression_stats
    print(f"\n📊 Pattern Statistics:")
    print(f"   Pattern savings: {stats.get('pattern_savings', 0):,} chars")
    
    # Analyze the actual content
    import re
    total_pattern_refs = 0
    patterns_found = set()
    
    for block in result.content_blocks:
        content = block.get('compressed', '')
        # Look for any pattern-like tokens
        found = re.findall(r'@[A-Z]+\d+|@[A-Za-z_]+\d+|AT_[A-Z]+\d+', content)
        patterns_found.update(found)
        total_pattern_refs += len(found)
    
    print(f"\n🔍 Pattern Analysis:")
    print(f"   Total pattern references: {total_pattern_refs}")
    print(f"   Unique patterns: {len(patterns_found)}")
    
    if patterns_found:
        # Check if they're escaped literals
        escaped = [p for p in patterns_found if p.startswith('AT_')]
        unexpanded = [p for p in patterns_found if p.startswith('@')]
        
        print(f"   Escaped literals: {len(escaped)}")
        print(f"   Unexpanded patterns: {len(unexpanded)}")
        
        if unexpanded:
            print(f"   ❌ PROBLEM: Unexpanded patterns found: {unexpanded[:5]}")
        else:
            print(f"   ✅ SUCCESS: All patterns expanded or safely escaped")
    else:
        print(f"   ✅ PERFECT: No patterns in output at all")
    
    # Sample the output
    print(f"\n📄 Sample Output:")
    print("-"*40)
    if result.content_blocks:
        for block in result.content_blocks[:2]:
            if block.get('compressed'):
                print(f"File: {block['id']}")
                print(block['compressed'][:200])
                print("...")
                break
    
    return len(patterns_found) == 0 or all(p.startswith('AT_') for p in patterns_found)

if __name__ == "__main__":
    success = asyncio.run(test_pattern_dict())
    
    if success:
        print("\n✅ PATTERN DICTIONARY TEST PASSED!")
    else:
        print("\n❌ PATTERN DICTIONARY TEST FAILED!")
#!/usr/bin/env python3
"""
Test the unified pattern manager
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_unified_patterns():
    # Create test files with lots of repeated patterns
    test_files = {}
    
    # Create files that will trigger pattern creation
    for i in range(20):
        test_files[f'module_{i}.py'] = f'''
import os
import sys
from typing import Dict, List, Optional

# This pattern should be detected
def validate_input(data):
    if not data:
        raise ValueError("Data cannot be empty")
    return True

# Another repeated pattern
def format_output(result):
    return f"Result: {{result}}"

class Module{i}:
    """Module {i} implementation"""
    
    def __init__(self):
        # Common initialization pattern
        self.data = []
        self.cache = {{}}
        self.config = {{"verbose": True}}
        
    def process(self, items: List) -> List:
        # Common processing pattern
        results = []
        for item in items:
            result = self.transform(item)
            results.append(result)
        return results
    
    def transform(self, item):
        # Repeated transformation logic
        if self.config.get("verbose"):
            print(f"Processing: {{item}}")
        return item * 2
        
    def cleanup(self):
        # Common cleanup pattern
        self.data = []
        self.cache = {{}}
        print("Cleanup complete")

# More repeated patterns
def main():
    module = Module{i}()
    module.process([1, 2, 3])
    module.cleanup()

if __name__ == "__main__":
    main()
'''
    
    compressor = TaskOptimizedCompression()
    
    print("="*60)
    print("TESTING UNIFIED PATTERN MANAGER")
    print("="*60)
    
    # Test with generation task
    result = await compressor.amplify_context('generate a monoscript', test_files)
    
    print(f"\n📊 Final Results:")
    print(f"   Files: {len(test_files)}")
    print(f"   Compression: {result.amplification_factor:.1f}x")
    
    # Check for any patterns in output
    import re
    all_content = ""
    for block in result.content_blocks:
        all_content += block.get('compressed', '')
    
    # Check for unexpanded patterns
    unexpanded = re.findall(r'@[A-Z]+\d+|@[A-Za-z_]+\d+', all_content)
    escaped = re.findall(r'AT_[A-Z]+\d+', all_content)
    
    print(f"\n🔍 Pattern Analysis:")
    print(f"   Unexpanded patterns: {len(set(unexpanded))}")
    print(f"   Escaped patterns: {len(set(escaped))}")
    
    if unexpanded:
        print(f"   ❌ PROBLEM: Unexpanded patterns found:")
        print(f"      {list(set(unexpanded))[:10]}")
    elif escaped:
        print(f"   ⚠️ WARNING: Escaped patterns found (should be expanded):")
        print(f"      {list(set(escaped))[:10]}")
    else:
        print(f"   ✅ SUCCESS: No patterns in output!")
    
    return len(unexpanded) == 0 and len(escaped) == 0

if __name__ == "__main__":
    success = asyncio.run(test_unified_patterns())
    
    if success:
        print("\n✅ UNIFIED PATTERN MANAGER TEST PASSED!")
    else:
        print("\n❌ UNIFIED PATTERN MANAGER TEST FAILED!")
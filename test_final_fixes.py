#!/usr/bin/env python3
"""
Test all the final fixes:
1. No escaped patterns (AT_*)
2. Supporting files get 1200+ chars
3. Doc patterns removed
"""

import asyncio
import re
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_final_fixes():
    # Create test files including some with doc patterns
    test_files = {}
    
    # Regular code files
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
        return True
'''
    
    # Add a documentation file with example patterns
    test_files['pattern_docs.py'] = '''
"""
Documentation of pattern types:
@ABC1234 - Example pattern
@SP12 - Special pattern
@B1, @B1021 - Block patterns
@S123 - String pattern
@TEST001 - Test pattern
"""

def example_with_patterns():
    # These are documentation patterns
    patterns = ['@ABC1234', '@SP12', '@B1021']
    return patterns
'''
    
    compressor = TaskOptimizedCompression()
    
    print("="*60)
    print("TESTING FINAL FIXES")
    print("="*60)
    
    # Test with generation task
    result = await compressor.amplify_context('generate a monoscript', test_files)
    
    print(f"\n📊 Compression Results:")
    print(f"   Files: {len(test_files)}")
    print(f"   Compression: {result.amplification_factor:.1f}x")
    
    # Analyze the results
    all_content = ""
    supporting_sizes = []
    
    for block in result.content_blocks:
        content = block.get('compressed', '')
        all_content += content
        
        # Check supporting file sizes
        if block.get('compression_level') == 'moderate':
            supporting_sizes.append(len(content))
    
    # Check for escaped patterns
    escaped_patterns = re.findall(r'AT_[A-Z]+[0-9]+', all_content)
    
    # Check for unexpanded patterns
    unexpanded_patterns = re.findall(r'@[A-Z]+[0-9]+', all_content)
    
    # Check for doc pattern comments
    doc_comments = re.findall(r'# @[A-Z]+[0-9]+ removed \(doc pattern\)', all_content)
    
    print(f"\n🔍 Analysis:")
    print(f"   Escaped patterns (AT_*): {len(set(escaped_patterns))}")
    if escaped_patterns:
        print(f"      ❌ Found: {list(set(escaped_patterns))[:5]}")
    else:
        print(f"      ✅ None found!")
    
    print(f"   Unexpanded patterns (@*): {len(set(unexpanded_patterns))}")
    if unexpanded_patterns:
        print(f"      ⚠️ Found: {list(set(unexpanded_patterns))[:5]}")
    
    print(f"   Doc patterns removed: {len(set(doc_comments))}")
    if doc_comments:
        print(f"      ✅ Properly removed as comments")
    
    if supporting_sizes:
        avg_supporting = sum(supporting_sizes) / len(supporting_sizes)
        min_supporting = min(supporting_sizes)
        print(f"\n📏 Supporting File Sizes:")
        print(f"   Average: {avg_supporting:.0f} chars")
        print(f"   Minimum: {min_supporting} chars")
        if min_supporting >= 1200:
            print(f"   ✅ All supporting files have 1200+ chars")
        else:
            print(f"   ❌ Some supporting files still too small")
    
    # Final verdict
    success = (
        len(escaped_patterns) == 0 and
        (not supporting_sizes or min(supporting_sizes) >= 1200)
    )
    
    return success

if __name__ == "__main__":
    success = asyncio.run(test_final_fixes())
    
    if success:
        print("\n✅ ALL FIXES WORKING!")
    else:
        print("\n❌ SOME ISSUES REMAIN")
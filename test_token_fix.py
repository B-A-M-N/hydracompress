#!/usr/bin/env python3
"""
Test that token counting and pattern expansion are fixed
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression
from core.tokenizer_ollama import OllamaTokenizer

async def test_fixes():
    """Test the fixes"""
    print("🧪 TESTING TOKEN COUNT AND PATTERN EXPANSION FIXES")
    print("="*60)
    
    # Create test files (85 files like the problem scenario)
    test_files = {}
    for i in range(85):
        test_files[f"file_{i}.py"] = f"""
import os
import sys

class Module{i}:
    def __init__(self):
        self.data = []
        self.config = {{}}
        
    def process(self, items):
        results = []
        for item in items:
            result = item * 2
            results.append(result)
        return results
    
    def validate(self):
        if not self.data:
            raise ValueError("Empty data")
        return True
        
def main():
    module = Module{i}()
    module.process([1, 2, 3])
    
if __name__ == "__main__":
    main()
""" * 2  # Make files bigger to test compression
    
    # Run compression
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context(
        "generate a monoscript combining all modules",
        test_files
    )
    
    print(f"\n📊 COMPRESSION RESULTS:")
    print(f"   Files: {len(test_files)}")
    print(f"   Original size: {result.original_size:,} chars")
    print(f"   Compressed size: {result.amplified_size:,} chars")
    print(f"   Compression: {result.amplification_factor:.1f}x")
    
    # Check actual tokens with tokenizer
    tokenizer = OllamaTokenizer()
    
    # Build the actual output
    all_content = ""
    for block in result.content_blocks:
        all_content += block.get('compressed', '')
        all_content += "\n\n"
    
    actual_tokens = tokenizer.count_tokens(all_content, "code")
    
    print(f"\n🔍 TOKEN VERIFICATION:")
    print(f"   Actual tokens: {actual_tokens:,}")
    print(f"   Target: 31,500")
    print(f"   Status: {'✅ FITS' if actual_tokens <= 31500 else '❌ OVERFLOW'}")
    
    # Check for patterns
    import re
    patterns_found = re.findall(r'@[A-Z]\d+|@[LES]\d+', all_content)
    
    print(f"\n🔍 PATTERN CHECK:")
    if patterns_found:
        print(f"   ❌ FAILED: {len(patterns_found)} patterns found!")
        print(f"   Examples: {patterns_found[:5]}")
    else:
        print(f"   ✅ PASSED: No patterns in output")
    
    # Success criteria
    success = (
        actual_tokens <= 31500 and  # Fits in context
        len(patterns_found) == 0     # No patterns
    )
    
    print(f"\n{'✅ ALL TESTS PASSED' if success else '❌ TESTS FAILED'}")
    return success

if __name__ == "__main__":
    success = asyncio.run(test_fixes())
    import sys
    sys.exit(0 if success else 1)
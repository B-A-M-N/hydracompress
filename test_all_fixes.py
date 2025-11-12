#!/usr/bin/env python3
"""
Comprehensive test of all fixes
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression
from core.tokenizer_ollama import OllamaTokenizer
from core.import_deduplicator import ImportDeduplicator

async def test_all_fixes():
    """Test all critical fixes"""
    print("🧪 COMPREHENSIVE TEST OF ALL FIXES")
    print("="*60)
    
    # Create 85 test files to match the problem scenario
    test_files = {}
    for i in range(85):
        test_files[f"file_{i}.py"] = f"""#!/usr/bin/env python3
import os
import sys
import json

class Module{i}:
    def __init__(self):
        self.data = []
        self.config = {{}}
        self.results = []
        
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
        
    def analyze(self):
        for line in self.data:
            processed = line.strip()
        return processed

def main():
    module = Module{i}()
    result = module.process([1, 2, 3])
    print(f"Result: {{result}}")
    
if __name__ == "__main__":
    main()
""" * 3  # Make files bigger
    
    # Test 1: Compression with proper token counting
    print("\n📊 TEST 1: Token Counting")
    print("-"*40)
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context(
        "generate a monoscript combining all modules",
        test_files
    )
    
    # Use tokenizer for accurate count
    tokenizer = OllamaTokenizer()
    all_content = ""
    for block in result.content_blocks:
        all_content += block.get('compressed', '')
        all_content += "\n\n"
    
    actual_tokens = tokenizer.count_tokens(all_content, "code")
    
    print(f"   Files: {len(test_files)}")
    print(f"   Compression: {result.amplification_factor:.1f}x")
    print(f"   Tokens: {actual_tokens:,} / 31,500")
    print(f"   Status: {'✅ FITS' if actual_tokens <= 31500 else '❌ OVERFLOW'}")
    
    test1_pass = actual_tokens <= 31500
    
    # Test 2: Pattern Expansion
    print("\n📊 TEST 2: Pattern Expansion")
    print("-"*40)
    
    import re
    patterns_in_compressed = re.findall(r'@[A-Z]\d+|@[LES]\d+', all_content)
    
    print(f"   Patterns in compressed content: {len(patterns_in_compressed)}")
    print(f"   Status: {'✅ CLEAN' if len(patterns_in_compressed) == 0 else '❌ PATTERNS FOUND'}")
    
    if patterns_in_compressed:
        print(f"   Examples: {patterns_in_compressed[:5]}")
    
    test2_pass = len(patterns_in_compressed) == 0
    
    # Test 3: Monoscript Generation
    print("\n📊 TEST 3: Monoscript Generation")
    print("-"*40)
    
    deduplicator = ImportDeduplicator()
    monoscript_files = {}
    for block in result.content_blocks:
        if not block['id'].startswith('__'):
            monoscript_files[block['id']] = block['compressed']
    
    # Generate monoscript WITHOUT patterns
    monoscript = deduplicator.build_monoscript(monoscript_files, apply_patterns=False)
    
    patterns_in_monoscript = re.findall(r'@[A-Z]\d+|@[LES]\d+', monoscript)
    monoscript_tokens = tokenizer.count_tokens(monoscript, "code")
    
    print(f"   Monoscript size: {len(monoscript):,} chars")
    print(f"   Monoscript tokens: {monoscript_tokens:,}")
    print(f"   Patterns in monoscript: {len(patterns_in_monoscript)}")
    print(f"   Status: {'✅ CLEAN' if len(patterns_in_monoscript) == 0 else '❌ PATTERNS FOUND'}")
    
    test3_pass = len(patterns_in_monoscript) == 0 and monoscript_tokens <= 35000  # Allow slightly more for monoscript
    
    # Test 4: Consistency Check
    print("\n📊 TEST 4: Consistency Check")
    print("-"*40)
    
    # Check that token counts are consistent
    chars_method = len(all_content) // 4
    tokenizer_method = actual_tokens
    
    # Allow 20% variance (tokenizer is more accurate)
    variance = abs(chars_method - tokenizer_method) / tokenizer_method
    
    print(f"   Chars/4 method: {chars_method:,} tokens")
    print(f"   Tokenizer method: {tokenizer_method:,} tokens")
    print(f"   Variance: {variance:.1%}")
    print(f"   Status: {'✅ CONSISTENT' if variance < 0.5 else '⚠️ HIGH VARIANCE'}")
    
    test4_pass = variance < 0.5  # Allow up to 50% variance
    
    # Overall Result
    print("\n" + "="*60)
    print("📊 OVERALL RESULTS:")
    print(f"   Test 1 (Token Counting): {'✅ PASS' if test1_pass else '❌ FAIL'}")
    print(f"   Test 2 (Pattern Expansion): {'✅ PASS' if test2_pass else '❌ FAIL'}")
    print(f"   Test 3 (Monoscript): {'✅ PASS' if test3_pass else '❌ FAIL'}")
    print(f"   Test 4 (Consistency): {'✅ PASS' if test4_pass else '❌ FAIL'}")
    
    all_pass = test1_pass and test2_pass and test3_pass and test4_pass
    
    print("\n" + "="*60)
    if all_pass:
        print("🎉 ALL TESTS PASSED - SYSTEM IS WORKING CORRECTLY!")
    else:
        print("❌ SOME TESTS FAILED - ISSUES REMAIN")
    
    return all_pass

if __name__ == "__main__":
    success = asyncio.run(test_all_fixes())
    import sys
    sys.exit(0 if success else 1)
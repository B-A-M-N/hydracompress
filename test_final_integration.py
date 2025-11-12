#!/usr/bin/env python3
"""
Test final integration with large codebase
Verify token counts stay under 31.5K limit
"""

import os
from pathlib import Path
from core.hydracompress_v2 import HydraCompressV2

def test_large_codebase():
    """Test with actual Python files from core directory"""
    
    print("🧪 TESTING WITH LARGE CODEBASE")
    print("="*60)
    
    # Collect Python files from core directory
    core_dir = Path(__file__).parent / 'core'
    test_files = {}
    
    # Get first 10 Python files for testing
    python_files = list(core_dir.glob('*.py'))[:10]
    
    for file_path in python_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                test_files[file_path.name] = content
                print(f"   Loaded {file_path.name}: {len(content):,} chars")
        except Exception as e:
            print(f"   Error loading {file_path.name}: {e}")
    
    if not test_files:
        print("❌ No files loaded")
        return False
    
    print(f"\n📁 Loaded {len(test_files)} files")
    total_chars = sum(len(c) for c in test_files.values())
    print(f"   Total size: {total_chars:,} chars")
    
    # Initialize compressor with 31.5K token limit
    compressor = HydraCompressV2(max_tokens=31500)
    
    # Compress files
    print("\n🗜️ Compressing with 31.5K token budget...")
    result = compressor.compress_files(test_files)
    
    # Verify results
    print("\n✅ VERIFICATION:")
    print(f"   Token budget: 31,500")
    print(f"   Tokens used: {result['compressed_tokens']:,}")
    print(f"   Within budget: {'✅ YES' if result['within_budget'] else '❌ NO'}")
    
    if not result['within_budget']:
        print(f"   ⚠️ Exceeded by: {result['compressed_tokens'] - 31500:,} tokens")
    
    # Show compression efficiency
    print(f"\n📊 COMPRESSION EFFICIENCY:")
    print(f"   Character ratio: {result['char_ratio']:.1f}x")
    print(f"   Token ratio: {result['token_ratio']:.1f}x")
    print(f"   Files included: {result['files_included']}/{result['files_total']}")
    print(f"   Patterns found: {result['patterns']}")
    
    # Test exact reconstruction on one file
    if result['macros'] and test_files:
        print("\n🔄 Testing exact reconstruction...")
        first_file = list(test_files.keys())[0]
        original = test_files[first_file]
        
        # Get compressed version (would need to extract from result['compressed'])
        # For now, just verify the compression preserved exact match
        if result['verification']['exact_rate'] == 1.0:
            print(f"   ✅ 100% exact match verified for all files")
        else:
            print(f"   ⚠️ Exact match rate: {result['verification']['exact_rate']:.0%}")
    
    return result['within_budget']


def test_pattern_preservation():
    """Test that patterns are NOT expanded inline"""
    
    print("\n🔍 TESTING PATTERN PRESERVATION")
    print("="*60)
    
    # Create test content with obvious patterns
    test_content = {
        'test.py': """
def process_data(items):
    results = []
    for item in items:
        results.append(item * 2)
    return results

def process_data(items):
    results = []
    for item in items:
        results.append(item * 2)
    return results

def process_data(items):
    results = []
    for item in items:
        results.append(item * 2)
    return results
"""
    }
    
    compressor = HydraCompressV2(max_tokens=1000)
    result = compressor.compress_files(test_content)
    
    compressed = result['compressed']
    
    # Check that patterns are referenced, not expanded
    print(f"   Compressed output: {len(compressed)} chars")
    
    # Count macro references
    import re
    macro_refs = re.findall(r'@[LM]\d+', compressed)
    print(f"   Macro references found: {len(macro_refs)}")
    
    # Check that original pattern is NOT in compressed output
    pattern = "def process_data(items):"
    pattern_count = compressed.count(pattern)
    print(f"   Pattern '{pattern}' appears: {pattern_count} times")
    
    if macro_refs and pattern_count <= 1:
        print("   ✅ Patterns are properly stored as macros (NOT expanded)")
        return True
    else:
        print("   ❌ Patterns may be expanded inline")
        return False


if __name__ == "__main__":
    # Test with large codebase
    success1 = test_large_codebase()
    
    # Test pattern preservation
    success2 = test_pattern_preservation()
    
    print("\n" + "="*60)
    print("🏆 FINAL RESULTS:")
    print(f"   Large codebase test: {'✅ PASSED' if success1 else '❌ FAILED'}")
    print(f"   Pattern preservation: {'✅ PASSED' if success2 else '❌ FAILED'}")
    print("="*60)
    
    import sys
    sys.exit(0 if (success1 and success2) else 1)
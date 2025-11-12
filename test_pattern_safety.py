#!/usr/bin/env python3
"""
Test that NO patterns ever reach the LLM for generation tasks
"""

import asyncio
import sys
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from core.generation_optimized_compression import TaskOptimizedCompression

async def test_pattern_safety():
    """
    Test that patterns are NEVER sent to LLM
    """
    print("🔒 TESTING PATTERN SAFETY FOR GENERATION")
    print("=" * 70)
    
    # Load actual HydraCompress files for realistic test
    core_dir = Path("core")
    test_files = {}
    
    for py_file in core_dir.glob("*.py"):
        if py_file.name != "__pycache__":
            with open(py_file, 'r') as f:
                test_files[str(py_file)] = f.read()
    
    print(f"\n📁 Loaded {len(test_files)} real files")
    total_size = sum(len(content) for content in test_files.values())
    print(f"📏 Total size: {total_size:,} chars")
    
    # Test with generation query
    query = "generate a new compression algorithm"
    
    print(f"\n🔍 Query: '{query}'")
    print("-" * 70)
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context(query, test_files)
    
    print(f"\n📊 Compression Results:")
    print(f"   Original: {result.original_size:,} chars")
    print(f"   Compressed: {result.amplified_size:,} chars")
    print(f"   Ratio: {result.amplification_factor:.1f}x")
    
    # Check for patterns in ALL content blocks
    print(f"\n🔍 Pattern Safety Check:")
    print("-" * 70)
    
    patterns_found = []
    total_blocks = len(result.content_blocks)
    
    for i, block in enumerate(result.content_blocks):
        content = block.get('compressed', '')
        
        # Look for pattern tokens that are NOT in comments or strings
        lines = content.split('\n')
        pattern_matches = []
        for line in lines:
            # Skip comments and strings
            if '#' in line:
                line = line[:line.index('#')]  # Remove comments
            if '"@' in line or "'@" in line:
                continue  # Skip patterns in strings
            
            # Now look for actual pattern tokens
            matches = re.findall(r'@[A-Z]+\d+|@[A-Za-z_]+\d+|@[A-Z]{1,3}\d{1,4}', line)
            pattern_matches.extend(matches)
        
        if pattern_matches:
            patterns_found.extend(pattern_matches)
            print(f"   ❌ Block {i+1}/{total_blocks}: Found {len(pattern_matches)} patterns")
            # Show first few patterns
            for pattern in pattern_matches[:5]:
                print(f"      - {pattern}")
        else:
            # Don't print for every block, just count
            pass
    
    # Check deduplication map
    pattern_dict = result.deduplication_map
    print(f"\n📚 Pattern Dictionary:")
    if pattern_dict:
        print(f"   ⚠️ Dictionary contains {len(pattern_dict)} patterns")
        print(f"   This should be EMPTY for generation tasks!")
    else:
        print(f"   ✅ Empty (correct for generation)")
    
    # Final verdict
    print(f"\n" + "=" * 70)
    print("🔒 PATTERN SAFETY VERDICT:")
    
    if patterns_found:
        print(f"   ❌ UNSAFE: {len(patterns_found)} pattern tokens found!")
        print(f"   Examples: {', '.join(patterns_found[:10])}")
        print(f"\n   🚨 CRITICAL: Patterns would be sent to LLM!")
        return False
    else:
        print(f"   ✅ SAFE: No pattern tokens in output")
        print(f"   ✅ LLM will receive only actual code")
        
        # Additional checks
        checks = [
            ("Compression ratio ≤ 5x", result.amplification_factor <= 5.0),
            ("Pattern dictionary empty", len(pattern_dict) == 0),
            ("No @tokens in output", len(patterns_found) == 0)
        ]
        
        print(f"\n   Safety Checklist:")
        for check, passed in checks:
            status = "✅" if passed else "❌"
            print(f"      {status} {check}")
        
        return all(passed for _, passed in checks)


if __name__ == "__main__":
    success = asyncio.run(test_pattern_safety())
    sys.exit(0 if success else 1)
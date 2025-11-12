#!/usr/bin/env python3
"""
Final Verification Test for HydraCompress
Ensures system is working correctly end-to-end
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from core.generation_optimized_compression import TaskOptimizedCompression
from core.pattern_expansion_verifier import PatternExpansionVerifier

async def test_final_system():
    """
    Run a complete end-to-end test of HydraCompress
    """
    print("🎯 FINAL VERIFICATION TEST FOR HYDRACOMPRESS")
    print("=" * 70)
    
    # Load all Python files from the core directory
    core_dir = Path("core")
    files = {}
    
    for py_file in core_dir.glob("*.py"):
        if py_file.name != "__pycache__":
            with open(py_file, 'r') as f:
                files[str(py_file)] = f.read()
    
    print(f"\n📁 Loaded {len(files)} files from core directory")
    total_size = sum(len(content) for content in files.values())
    print(f"📏 Total size: {total_size:,} chars")
    
    # Test with a generation query
    query = "generate a new data processing pipeline with error handling"
    
    print(f"\n🔍 Query: '{query}'")
    print("-" * 70)
    
    # Initialize task-optimized compression
    compressor = TaskOptimizedCompression()
    
    # Run compression
    result = await compressor.amplify_context(query, files)
    
    print(f"\n📊 Compression Results:")
    print(f"   Original: {result.original_size:,} chars")
    print(f"   Compressed: {result.amplified_size:,} chars")
    print(f"   Ratio: {result.amplification_factor:.1f}x")
    print(f"   Tokens: ~{result.amplified_size // 4:,}")
    
    # Build the final context
    final_context = ""
    for block in result.content_blocks:
        final_context += block['compressed'] + "\n"
    
    # Verify patterns are expanded
    print(f"\n🔬 Pattern Expansion Verification:")
    verifier = PatternExpansionVerifier()
    verification = verifier.verify_expansion(final_context)
    
    if verification['passed']:
        print("   ✅ All patterns expanded - Safe for LLM!")
    else:
        print(f"   ❌ {verification['remaining_count']} patterns remain")
        for token, line_num, _ in verification['remaining_patterns'][:3]:
            print(f"      Line {line_num}: {token}")
    
    # Check for specific issues we fixed
    print(f"\n🐛 Critical Issues Check:")
    
    # Check for whitespace duplication
    lines = final_context.split('\n')
    empty_count = sum(1 for line in lines if not line.strip())
    print(f"   Empty lines: {empty_count} (should be < 100)")
    
    # Check for placeholder text (also check without hashtag)
    placeholder_count = final_context.count("[UNIQUE LOGIC PRESERVED]")
    print(f"   Placeholder text: {placeholder_count} occurrences (should be 0)")
    
    # Check for pattern tokens
    pattern_count = sum(1 for token in ['@B', '@L', '@S', '@P'] if token in final_context)
    print(f"   Pattern tokens: {pattern_count} types (should be 0)")
    
    # Check token budget
    if result.amplified_size // 4 <= 31500:
        print(f"   Token budget: ✅ Within 32K limit")
    else:
        print(f"   Token budget: ❌ Exceeds 32K limit!")
    
    # Final verdict
    print(f"\n{'=' * 70}")
    
    all_passed = (
        verification['passed'] and
        empty_count < 100 and
        placeholder_count == 0 and
        pattern_count == 0 and
        result.amplified_size // 4 <= 31500
    )
    
    if all_passed:
        print("🎉 ALL CHECKS PASSED - HydraCompress is working correctly!")
        return True
    else:
        print("❌ Some checks failed - Review the issues above")
        return False


if __name__ == "__main__":
    success = asyncio.run(test_final_system())
    sys.exit(0 if success else 1)
#!/usr/bin/env python3
"""
Find and fix the token calculation bug
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_token_bug():
    """Test to find where 81,194 tokens is coming from"""
    
    # Create test files
    test_files = {}
    for i in range(100):
        test_files[f'file_{i:03d}.py'] = f"""
def function_{i}():
    return "result_{i}"
"""
    
    print("🔍 DEBUGGING TOKEN CALCULATION BUG")
    print("=" * 70)
    
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    # Run compression
    result = await framework.amplify_context("combine all files", test_files)
    
    print(f"\n📊 COMPRESSION RESULT:")
    print(f"   Blocks: {len(result.content_blocks)}")
    print(f"   Original size: {result.original_size:,} chars")
    print(f"   Compressed size: {result.amplified_size:,} chars")
    print(f"   Compression: {result.amplification_factor:.1f}x")
    
    # Calculate tokens correctly
    correct_tokens = result.amplified_size // 4
    print(f"\n✅ CORRECT TOKEN CALCULATION:")
    print(f"   {result.amplified_size:,} chars / 4 = {correct_tokens:,} tokens")
    
    # Check if there's a bug somewhere multiplying
    wrong_tokens = result.amplified_size * result.amplification_factor
    print(f"\n❌ WRONG CALCULATION (BUG):")
    print(f"   {result.amplified_size:,} chars * {result.amplification_factor:.1f}x = {wrong_tokens:,} tokens")
    
    # Build context like standalone_app does
    print(f"\n🔧 BUILDING CONTEXT LIKE STANDALONE_APP:")
    context = ""
    for block in result.content_blocks:
        context += f"\n{'='*40}\n"
        context += f"File: {block['id']} ({block.get('compression_level', 'unknown')} compression)\n"
        context += f"{'='*40}\n"
        context += block['compressed']
        context += "\n"
    
    total_context_size = len(context)
    context_tokens = total_context_size // 4
    
    print(f"   Context with headers: {total_context_size:,} chars")
    print(f"   Context tokens: {context_tokens:,} tokens")
    
    # Calculate overhead
    overhead = total_context_size - result.amplified_size
    print(f"\n📊 OVERHEAD FROM HEADERS:")
    print(f"   Compressed content: {result.amplified_size:,} chars")
    print(f"   With headers: {total_context_size:,} chars")
    print(f"   Overhead: {overhead:,} chars ({overhead/len(result.content_blocks):.0f} chars per block)")
    
    # The bug might be in the message output
    print(f"\n🐛 CHECKING FOR BUG:")
    if wrong_tokens > 80000 and wrong_tokens < 82000:
        print(f"   ⚠️ This matches the 81,194 bug!")
        print(f"   The bug is: multiplying chars by compression ratio")
        print(f"   Should be: dividing chars by 4")
    
    return correct_tokens

def main():
    print("🔬 FINDING TOKEN CALCULATION BUG")
    asyncio.run(test_token_bug())

if __name__ == "__main__":
    main()
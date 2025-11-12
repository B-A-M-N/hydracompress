#!/usr/bin/env python3
"""
Debug test to see what patterns are not being expanded
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from core.generation_optimized_compression import TaskOptimizedCompression
from core.pattern_expansion_verifier import PatternExpansionVerifier

async def debug_patterns():
    """
    Debug why patterns aren't being expanded
    """
    print("🐛 DEBUGGING PATTERN EXPANSION")
    print("=" * 70)
    
    # Simple test file
    test_files = {
        'test.py': """
def process_data(items):
    results = []
    for item in items:
        result = item * 2
        results.append(result)
    return results

def analyze_data(items):
    results = []
    for item in items:
        result = item * 2
        results.append(result)
    return results
"""
    }
    
    query = "debug the data processing"
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context(query, test_files)
    
    # Get the final context
    final_context = ""
    for block in result.content_blocks:
        final_context += block['compressed'] + "\n"
    
    print("\n📄 FINAL CONTEXT:")
    print("-" * 70)
    print(final_context[:2000])  # First 2000 chars
    
    # Check for patterns
    print("\n🔍 PATTERN CHECK:")
    verifier = PatternExpansionVerifier()
    remaining = verifier.find_pattern_tokens(final_context)
    
    if remaining:
        print(f"   Found {len(remaining)} pattern tokens:")
        for token, line_num, line_content in remaining[:10]:
            print(f"      Line {line_num}: {token} in '{line_content[:60]}...'")
    else:
        print("   ✅ No pattern tokens found!")
    
    return len(remaining) == 0


if __name__ == "__main__":
    success = asyncio.run(debug_patterns())
    sys.exit(0 if success else 1)
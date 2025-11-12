#!/usr/bin/env python3
"""
End-to-End Test for Pattern Expansion in HydraCompress
Ensures patterns are ALWAYS expanded before sending to LLM
"""

import asyncio
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from core.generation_optimized_compression import TaskOptimizedCompression
from core.pattern_expansion_verifier import PatternExpansionVerifier
from core.meta_sampling_engine import MetaSamplingEngine

async def test_pattern_expansion():
    """
    Test that patterns are fully expanded in the final output
    """
    print("🧪 TESTING PATTERN EXPANSION IN HYDRACOMPRESS")
    print("=" * 70)
    
    # Create test files with repeating patterns
    test_files = {
        'module1.py': """
import os
import sys
from typing import Dict, List

class DataProcessor:
    def __init__(self):
        self.data = []
        self.config = {}
        self.cache = {}
    
    def process_data(self, items):
        results = []
        for item in items:
            # Process each item
            result = self.transform(item)
            results.append(result)
        return results
    
    def transform(self, item):
        # Apply transformation
        return item * 2
    
    def validate(self, data):
        # Validate data
        if not data:
            raise ValueError("Empty data")
        return True
""",
        'module2.py': """
import os
import sys
from typing import Dict, List

class DataAnalyzer:
    def __init__(self):
        self.data = []
        self.config = {}
        self.cache = {}
    
    def analyze_data(self, items):
        results = []
        for item in items:
            # Process each item
            result = self.compute(item)
            results.append(result)
        return results
    
    def compute(self, item):
        # Apply transformation
        return item * 3
    
    def validate(self, data):
        # Validate data
        if not data:
            raise ValueError("Empty data")
        return True
""",
        'module3.py': """
import os
import sys
from typing import Dict, List

class DataManager:
    def __init__(self):
        self.data = []
        self.config = {}
        self.cache = {}
    
    def manage_data(self, items):
        results = []
        for item in items:
            # Process each item
            result = self.handle(item)
            results.append(result)
        return results
    
    def handle(self, item):
        # Apply transformation
        return item * 4
    
    def validate(self, data):
        # Validate data
        if not data:
            raise ValueError("Empty data")
        return True
"""
    }
    
    # Test with generation task (should expand patterns)
    print("\n1️⃣ Testing GENERATE task (patterns should be expanded)...")
    print("-" * 60)
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context(
        "generate a new data pipeline",
        test_files
    )
    
    # Get the final context that would be sent to LLM
    final_context = ""
    for block in result.content_blocks:
        final_context += block['compressed'] + "\n"
    
    # Verify no patterns remain
    verifier = PatternExpansionVerifier()
    verification = verifier.verify_expansion(final_context)
    
    print(f"\n📊 Compression Results:")
    print(f"   Original size: {result.original_size:,} chars")
    print(f"   Compressed size: {result.amplified_size:,} chars")
    print(f"   Compression ratio: {result.amplification_factor:.1f}x")
    print(f"   Estimated tokens: {result.amplified_size // 4:,}")
    
    print(f"\n🔍 Pattern Expansion Verification:")
    print(verifier.generate_verification_summary(verification))
    
    # Check for common pattern tokens
    pattern_tokens = ['@B', '@L', '@S', '@P', '@SP', '@PAT']
    patterns_found = []
    for token in pattern_tokens:
        if token in final_context:
            # Count occurrences
            count = final_context.count(token)
            if count > 0:
                patterns_found.append(f"{token}: {count} occurrences")
    
    if patterns_found:
        print(f"\n❌ FAILURE: Pattern tokens found in final output:")
        for p in patterns_found:
            print(f"   {p}")
        
        # Show sample of where patterns appear
        lines = final_context.split('\n')
        for i, line in enumerate(lines[:200], 1):  # Check first 200 lines
            for token in pattern_tokens:
                if token in line and not any(skip in line for skip in ['# Pattern', '# @']):
                    print(f"   Line {i}: {line[:80]}...")
                    break
        return False
    else:
        print(f"\n✅ SUCCESS: No pattern tokens in final output!")
    
    # Test with non-generation task (patterns may remain for efficiency)
    print("\n2️⃣ Testing ANALYZE task (patterns may remain for efficiency)...")
    print("-" * 60)
    
    result2 = await compressor.amplify_context(
        "analyze the code structure",
        test_files
    )
    
    final_context2 = ""
    for block in result2.content_blocks:
        final_context2 += block['compressed'] + "\n"
    
    verification2 = verifier.verify_expansion(final_context2)
    
    print(f"\n📊 Compression Results:")
    print(f"   Original size: {result2.original_size:,} chars")
    print(f"   Compressed size: {result2.amplified_size:,} chars")
    print(f"   Compression ratio: {result2.amplification_factor:.1f}x")
    
    print(f"\n🔍 Pattern Status:")
    if verification2['passed']:
        print("   Patterns expanded (safe for analysis)")
    else:
        print(f"   Patterns present: {verification2['remaining_count']} (OK for non-generation)")
    
    # Test meta-sampling specifically
    print("\n3️⃣ Testing Meta-Sampling Pattern Expansion...")
    print("-" * 60)
    
    meta_sampler = MetaSamplingEngine()
    sample_content = test_files['module1.py']
    sampled, patterns = meta_sampler.meta_sample(sample_content, target_ratio=0.2)
    
    # Prepare for generation (should expand)
    prepared = meta_sampler.prepare_file_with_patterns(sampled)
    
    verification3 = verifier.verify_expansion(prepared)
    print(f"   Original: {len(sample_content)} chars")
    print(f"   Sampled: {len(sampled)} chars")
    print(f"   Prepared: {len(prepared)} chars")
    print(f"   Patterns created: {len(patterns)}")
    print(verifier.generate_verification_summary(verification3))
    
    return verification['passed']


if __name__ == "__main__":
    success = asyncio.run(test_pattern_expansion())
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 ALL TESTS PASSED - Patterns are properly expanded!")
        sys.exit(0)
    else:
        print("❌ TEST FAILED - Patterns remain in output!")
        sys.exit(1)
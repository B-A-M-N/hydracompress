#!/usr/bin/env python3
"""
Test all generation improvements to HydraCompress
Ensures compression is appropriate for code generation tasks
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from core.generation_optimized_compression import TaskOptimizedCompression
from core.pattern_expansion_verifier import PatternExpansionVerifier
from core.token_estimator import TokenEstimator

async def test_generation_improvements():
    """
    Test that generation compression is optimized correctly
    """
    print("🧪 TESTING GENERATION IMPROVEMENTS")
    print("=" * 70)
    
    # Create realistic test files
    test_files = {}
    
    # Generate 30 files to simulate a real codebase
    for i in range(30):
        test_files[f'module_{i}.py'] = f"""
import os
import sys
from typing import Dict, List, Optional

class DataProcessor_{i}:
    '''Processor for data type {i}'''
    
    def __init__(self):
        self.data = []
        self.config = {{}}
        self.cache = {{}}
        self.index = {i}
    
    def process_data(self, items: List[str]) -> Dict[str, int]:
        '''Process items and return counts'''
        results = {{}}
        for item in items:
            # Unique processing logic for processor {i}
            processed = self.transform_{i}(item)
            results[item] = len(processed)
        return results
    
    def transform_{i}(self, item: str) -> str:
        '''Unique transformation for processor {i}'''
        # This is unique logic that should be preserved
        return item * {i+1} + f"_processed_{i}"
    
    def validate(self, data: Dict) -> bool:
        '''Standard validation - can be pattern'''
        if not data:
            raise ValueError("Empty data")
        return True
    
    def save(self, data: Dict) -> None:
        '''Standard save - can be pattern'''
        with open(f'output_{i}.json', 'w') as f:
            json.dump(data, f)

def utility_function_{i}(data: List) -> List:
    '''Utility function {i}'''
    return [x * {i+1} for x in data]
"""
    
    all_tests_passed = True
    
    # Test 1: Compression Ratio Check
    print("\n1️⃣ Testing Generation Compression Ratio...")
    print("-" * 60)
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context(
        "generate a new feature with error handling",
        test_files
    )
    
    compression_ratio = result.amplification_factor
    print(f"   Compression ratio: {compression_ratio:.1f}x")
    
    if compression_ratio <= 5.0:
        print(f"   ✅ Compression capped at 5x or less (actual: {compression_ratio:.1f}x)")
    else:
        print(f"   ❌ Compression too high: {compression_ratio:.1f}x (should be ≤ 5x)")
        all_tests_passed = False
    
    # Test 2: Code Preservation Check
    print("\n2️⃣ Testing Code Preservation...")
    print("-" * 60)
    
    # Build final context
    final_context = ""
    for block in result.content_blocks:
        final_context += block['compressed'] + "\n"
    
    # Calculate actual preservation ratio
    original_size = sum(len(content) for content in test_files.values())
    compressed_size = len(final_context)
    preservation_ratio = compressed_size / original_size
    
    print(f"   Original: {original_size:,} chars")
    print(f"   Compressed: {compressed_size:,} chars")
    print(f"   Preservation: {preservation_ratio*100:.1f}%")
    
    if preservation_ratio >= 0.20:  # At least 20% preserved
        print(f"   ✅ Adequate code preservation (≥20%)")
    else:
        print(f"   ❌ Insufficient preservation: {preservation_ratio*100:.1f}% (need ≥20%)")
        all_tests_passed = False
    
    # Test 3: Pattern Expansion Verification
    print("\n3️⃣ Testing Pattern Expansion...")
    print("-" * 60)
    
    verifier = PatternExpansionVerifier()
    verification = verifier.verify_expansion(final_context)
    
    if verification['passed']:
        print("   ✅ All patterns expanded - no @tokens in output")
    else:
        print(f"   ❌ {verification['remaining_count']} patterns not expanded")
        # Show some examples
        for token, line_num, _ in verification['remaining_patterns'][:3]:
            print(f"      Line {line_num}: {token}")
        all_tests_passed = False
    
    # Test 4: Full Example Preservation
    print("\n4️⃣ Testing Full Example Preservation...")
    print("-" * 60)
    
    # Check if at least one full method implementation is preserved
    full_methods_found = 0
    for i in range(30):
        # Look for unique transform methods
        if f"transform_{i}" in final_context and f"* {i+1}" in final_context:
            full_methods_found += 1
    
    print(f"   Full method implementations found: {full_methods_found}")
    
    if full_methods_found >= 5:  # At least some full examples
        print(f"   ✅ Full examples preserved ({full_methods_found} found)")
    else:
        print(f"   ❌ Too few full examples: {full_methods_found} (need ≥5)")
        all_tests_passed = False
    
    # Test 5: Token Budget Check
    print("\n5️⃣ Testing Token Budget...")
    print("-" * 60)
    
    estimator = TokenEstimator("gpt-4")
    token_estimate = estimator.estimate_tokens(final_context, "code")
    tokens = token_estimate['total_tokens']
    
    print(f"   Estimated tokens: {tokens:,}")
    print(f"   Target limit: 31,500")
    
    if tokens <= 31500:
        print(f"   ✅ Within token budget")
    else:
        print(f"   ❌ Exceeds token budget: {tokens:,} > 31,500")
        all_tests_passed = False
    
    # Test 6: Class/Method Signatures
    print("\n6️⃣ Testing Signature Preservation...")
    print("-" * 60)
    
    # Count class and method signatures
    class_count = final_context.count("class DataProcessor")
    def_count = final_context.count("def ")
    
    print(f"   Classes found: {class_count}")
    print(f"   Methods/functions found: {def_count}")
    
    if class_count >= 10 and def_count >= 20:
        print(f"   ✅ Adequate signature preservation")
    else:
        print(f"   ❌ Insufficient signatures: {class_count} classes, {def_count} methods")
        all_tests_passed = False
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 GENERATION IMPROVEMENT SUMMARY:")
    
    checklist = [
        ("Compression ≤ 5x", compression_ratio <= 5.0),
        ("Code preservation ≥ 20%", preservation_ratio >= 0.20),
        ("All patterns expanded", verification['passed']),
        ("Full examples included", full_methods_found >= 5),
        ("Within token budget", tokens <= 31500),
        ("Signatures preserved", class_count >= 10 and def_count >= 20)
    ]
    
    for check, passed in checklist:
        status = "✅" if passed else "❌"
        print(f"   {status} {check}")
    
    if all_tests_passed:
        print("\n✅ ALL GENERATION IMPROVEMENTS WORKING!")
        return True
    else:
        print("\n❌ Some improvements need adjustment")
        return False


if __name__ == "__main__":
    success = asyncio.run(test_generation_improvements())
    sys.exit(0 if success else 1)
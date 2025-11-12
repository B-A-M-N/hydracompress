#!/usr/bin/env python3
"""
Test that generation fixes work:
1. 30% preservation minimum
2. Patterns expanded
3. Actual implementations included
4. Clear instructions to LLM
"""

import sys
sys.path.insert(0, '.')
from core.meta_sampling_engine import MetaSamplingEngine
from core.emergency_fix import FixedCompressionPipeline

def test_generation_fixes():
    """Test the fixes for generation tasks"""
    
    print("=" * 60)
    print("TESTING GENERATION FIXES")
    print("=" * 60)
    
    # Test code with actual implementation
    test_code = '''
import os
import re
from typing import Dict, List

class CompressionEngine:
    """Main compression engine"""
    
    def __init__(self):
        self.patterns = {}
        self.cache = {}
        self.compression_ratio = 0
    
    def compress(self, content: str) -> Dict:
        """Compress content using pattern extraction"""
        # Extract patterns
        patterns = self.extract_patterns(content)
        
        # Apply compression
        compressed = content
        for pattern_id, pattern_text in patterns.items():
            compressed = compressed.replace(pattern_text, pattern_id)
        
        # Calculate ratio
        self.compression_ratio = len(content) / max(1, len(compressed))
        
        return {
            'compressed': compressed,
            'patterns': patterns,
            'ratio': self.compression_ratio
        }
    
    def extract_patterns(self, content: str) -> Dict:
        """Extract reusable patterns from content"""
        patterns = {}
        lines = content.split('\\n')
        
        # Find repeated lines
        from collections import Counter
        line_counts = Counter(lines)
        
        pattern_id = 0
        for line, count in line_counts.items():
            if count >= 2 and len(line) > 20:
                pattern_id += 1
                patterns[f'@P{pattern_id}'] = line
        
        return patterns
    
    def decompress(self, compressed: str, patterns: Dict) -> str:
        """Decompress by expanding patterns"""
        decompressed = compressed
        
        for pattern_id, pattern_text in patterns.items():
            decompressed = decompressed.replace(pattern_id, pattern_text)
        
        return decompressed

def main():
    engine = CompressionEngine()
    test_data = "Sample data\\n" * 10
    result = engine.compress(test_data)
    print(f"Compression ratio: {result['ratio']:.2f}x")
'''
    
    print("\n1. Testing MetaSamplingEngine with 30% for generation:")
    print("-" * 60)
    
    sampler = MetaSamplingEngine()
    
    # Test with generation task
    sampled, patterns = sampler.meta_sample(test_code, target_ratio=0.2, task_type='generate')
    
    original_size = len(test_code)
    sampled_size = len(sampled)
    actual_ratio = sampled_size / original_size
    
    print(f"Original size: {original_size} chars")
    print(f"Sampled size: {sampled_size} chars")
    print(f"Preservation ratio: {actual_ratio:.1%}")
    
    # Check if 30% minimum was enforced
    if actual_ratio >= 0.29:  # Allow small tolerance
        print("✅ 30% minimum preservation enforced for generation")
    else:
        print(f"❌ Only {actual_ratio:.1%} preserved (should be ≥30%)")
    
    # Check for actual implementations
    has_implementation = 'def compress' in sampled and 'return' in sampled
    has_logic = 'for ' in sampled or 'if ' in sampled
    
    print(f"\nImplementation check:")
    print(f"  Has method implementations: {'✅' if has_implementation else '❌'}")
    print(f"  Has logic (for/if): {'✅' if has_logic else '❌'}")
    
    # Get instructions
    instructions = sampler.get_global_instructions(patterns, task_type='generate')
    
    print(f"\nInstructions check:")
    has_clear_instructions = 'WORKING' in instructions and 'DO NOT use placeholders' in instructions
    print(f"  Has clear generation instructions: {'✅' if has_clear_instructions else '❌'}")
    
    print("\nSample of instructions:")
    print("-" * 40)
    print(instructions[:400])
    print("-" * 40)
    
    # Test emergency pipeline
    print("\n2. Testing Emergency Pipeline with generation:")
    print("-" * 60)
    
    pipeline = FixedCompressionPipeline()
    
    test_files = {
        'engine.py': test_code,
        'utils.py': 'def helper(): return "test"' * 20
    }
    
    result = pipeline.compress_for_generation(
        test_files, 
        target_tokens=5000,
        task_type='generate'
    )
    
    print(f"\nEmergency pipeline results:")
    print(f"  Compression ratio: {result['compression_ratio']:.1f}x")
    print(f"  Size: {result['size']} chars")
    print(f"  Patterns expanded: {result['patterns_expanded']}")
    
    # Check no patterns remain
    has_patterns = '@P' in result['content'] or '@L' in result['content']
    print(f"  Patterns in output: {'❌ Found patterns!' if has_patterns else '✅ No patterns (expanded)'}")
    
    # Check for implementations
    has_real_code = 'def ' in result['content'] and 'return' in result['content']
    print(f"  Has real implementations: {'✅' if has_real_code else '❌'}")
    
    print("\nSample of output:")
    print("-" * 40)
    print(result['content'][:600])
    print("-" * 40)
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    all_checks = [
        actual_ratio >= 0.29,
        has_implementation,
        has_logic,
        has_clear_instructions,
        not has_patterns,
        has_real_code
    ]
    
    if all(all_checks):
        print("✅ ALL GENERATION FIXES WORKING!")
        print("\nThe system now:")
        print("  • Preserves at least 30% for generation")
        print("  • Includes actual implementations")
        print("  • Expands all patterns")
        print("  • Provides clear instructions to LLM")
    else:
        print("❌ Some fixes still needed")
    
    return all(all_checks)


if __name__ == "__main__":
    success = test_generation_fixes()
    exit(0 if success else 1)
#!/usr/bin/env python3
"""
Test syntactic fidelity of HydraCompress
Ensures we achieve 75%+ syntactic accuracy for uploaded files
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.syntax_preserving_compressor import SyntaxPreservingCompressor
from core.fidelity_manager import FidelityManager
from core.code_pattern_extractor import CodePatternExtractor
import json

def test_syntactic_fidelity_on_file(file_path: str):
    """Test syntactic fidelity on a single file"""
    
    print(f"\n{'='*60}")
    print(f"Testing: {file_path}")
    print(f"{'='*60}")
    
    # Read the file
    with open(file_path, 'r') as f:
        content = f.read()
    
    original_size = len(content)
    print(f"Original size: {original_size:,} chars")
    
    # Test 1: Syntax-preserving compression
    print("\n--- Syntax-Preserving Compressor ---")
    syntax_compressor = SyntaxPreservingCompressor(min_syntactic_fidelity=0.75)
    compressed, patterns, syntactic_fidelity = syntax_compressor.compress_with_syntax_preservation(content)
    
    compressed_size = len(compressed)
    compression_ratio = original_size / compressed_size if compressed_size > 0 else 0
    
    print(f"Compressed size: {compressed_size:,} chars")
    print(f"Compression ratio: {compression_ratio:.2f}x")
    print(f"Patterns found: {len(patterns)}")
    print(f"Syntactic fidelity: {syntactic_fidelity:.1%} {'✅' if syntactic_fidelity >= 0.75 else '❌'}")
    
    # Show pattern breakdown
    if patterns:
        pattern_types = {}
        for p in patterns.values():
            ptype = p.get('type', 'unknown')
            pattern_types[ptype] = pattern_types.get(ptype, 0) + 1
        print(f"Pattern types: {json.dumps(pattern_types, indent=2)}")
    
    # Test 2: Code pattern extraction
    print("\n--- Code Pattern Extractor ---")
    code_extractor = CodePatternExtractor()
    code_compressed, code_patterns, code_metrics = code_extractor.extract_code_patterns(content)
    
    print(f"Compressed size: {code_metrics['compressed_size']:,} chars")
    print(f"Pattern dict size: {code_metrics['pattern_dict_size']:,} chars")
    print(f"Total size: {code_metrics['total_size']:,} chars")
    print(f"Compression ratio: {code_metrics['compression_ratio']:.2f}x")
    print(f"Patterns found: {code_metrics['patterns_found']}")
    if 'pattern_types' in code_metrics:
        print(f"Pattern types: {json.dumps(dict(code_metrics['pattern_types']), indent=2)}")
    
    # Test 3: Fidelity manager calculation
    print("\n--- Fidelity Manager ---")
    fidelity_mgr = FidelityManager(preserve_originals=False)
    
    # Test on syntax-preserved version
    syntax_fidelity_calc = fidelity_mgr.calculate_syntactic_fidelity(content, compressed)
    print(f"Syntactic fidelity (syntax-preserved): {syntax_fidelity_calc:.1%}")
    
    # Test on code-pattern version
    code_syntax_fidelity = fidelity_mgr.calculate_syntactic_fidelity(content, code_compressed)
    print(f"Syntactic fidelity (code-patterns): {code_syntax_fidelity:.1%}")
    
    # Calculate all fidelity scores
    fidelity_scores = fidelity_mgr.calculate_fidelity(content, compressed, patterns)
    print(f"\nAll fidelity scores (syntax-preserved):")
    print(f"  Semantic: {fidelity_scores['semantic']:.1%}")
    print(f"  Syntactic: {fidelity_scores['syntactic']:.1%}")
    print(f"  Functional: {fidelity_scores['functional']:.1%}")
    
    return {
        'file': file_path,
        'original_size': original_size,
        'syntactic_fidelity': syntactic_fidelity,
        'compression_ratio': compression_ratio,
        'patterns': len(patterns),
        'passed': syntactic_fidelity >= 0.75
    }

def main():
    """Test syntactic fidelity on multiple Python files"""
    
    # Test files - use our own source files
    test_files = [
        'core/syntax_preserving_compressor.py',
        'core/fidelity_manager.py',
        'core/code_pattern_extractor.py',
        'core/compression_safety.py',
        'core/hydracompress.py',
    ]
    
    results = []
    
    for file_path in test_files:
        if os.path.exists(file_path):
            result = test_syntactic_fidelity_on_file(file_path)
            results.append(result)
        else:
            print(f"⚠️ File not found: {file_path}")
    
    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    
    passed = sum(1 for r in results if r['passed'])
    total = len(results)
    
    print(f"\nFiles tested: {total}")
    print(f"Passed (≥75% syntactic): {passed}/{total} ({passed/total*100:.0f}%)")
    
    print("\nDetailed results:")
    for r in results:
        status = '✅' if r['passed'] else '❌'
        print(f"{status} {r['file']:50} {r['syntactic_fidelity']:.1%} fidelity, {r['compression_ratio']:.1f}x compression")
    
    avg_fidelity = sum(r['syntactic_fidelity'] for r in results) / len(results) if results else 0
    print(f"\nAverage syntactic fidelity: {avg_fidelity:.1%}")
    
    if avg_fidelity >= 0.75:
        print("\n✅ SUCCESS: Average syntactic fidelity meets 75% requirement!")
    else:
        print(f"\n❌ FAILURE: Average syntactic fidelity {avg_fidelity:.1%} below 75% requirement")
        print("\nNeed to improve:")
        print("1. Better pattern detection")
        print("2. Preserve more syntactic structures")
        print("3. Less aggressive compression")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Test with edge case content (class + repeated chars)
"""

import sys
import os

sys.path.insert(0, os.getcwd())

def test_edge_case():
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    # Edge case content - just like in the test
    edge_content = 'class HydraCompress:\n' + 'x' * 55000
    
    print("🔍 TESTING EDGE CASE CONTENT")
    print("=" * 70)
    print(f"Content: 'class HydraCompress:\\n' + 'x' * 55000")
    print(f"Total size: {len(edge_content)} chars")
    
    # Extract code sections to see what it finds
    sections = framework.extract_code_sections_with_bodies(edge_content)
    print(f"\n📊 Code sections found: {len(sections)}")
    for i, section in enumerate(sections):
        print(f"   {i+1}. {section['type']}: {section['signature']}")
        print(f"      Body lines: {len(section['body_lines'])}")
    
    # Test preserve_essential_code with this edge case
    print("\n📊 Testing preserve_essential_code with targets:")
    
    for target in [100, 500, 1000, 2000, 5000]:
        result = framework.preserve_essential_code(edge_content, target)
        print(f"\n   Target: {target:4d} chars → Result: {len(result):4d} chars ({len(result)/target*100:.0f}%)")
        print(f"   Content: {repr(result[:100])}...")
    
    # Test compress_file_intelligently
    print("\n\n📊 Testing compress_file_intelligently:")
    result = framework.compress_file_intelligently(edge_content, 2000, 25.0)
    print(f"   Target: 2000 chars, Ratio: 25.0x")
    print(f"   Result: {len(result)} chars")
    print(f"   Content: {repr(result[:200])}...")

if __name__ == "__main__":
    test_edge_case()
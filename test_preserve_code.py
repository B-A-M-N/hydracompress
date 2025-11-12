#!/usr/bin/env python3
"""
Test preserve_essential_code function directly
"""

import sys
import os

sys.path.insert(0, os.getcwd())

def test_preserve():
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    # Test content
    test_content = """import os
import sys
from typing import Dict

class HydraCompress:
    def __init__(self):
        self.compression_ratio = 1.0
        self.data = {}
        
    def compress(self, content: str) -> str:
        # Compress the content
        result = content[:100]
        return result
        
    def decompress(self, compressed: str) -> str:
        # Decompress the content
        return compressed * 2
        
def main():
    hydra = HydraCompress()
    data = "test data" * 1000
    compressed = hydra.compress(data)
    print(f"Compressed: {len(compressed)}")
"""
    
    print("🔍 TESTING preserve_essential_code")
    print("=" * 70)
    print(f"Original content: {len(test_content)} chars")
    
    # Test with different target sizes
    target_sizes = [100, 500, 1000, 2000, 5000]
    
    for target in target_sizes:
        print(f"\n📊 Target size: {target} chars")
        result = framework.preserve_essential_code(test_content, target)
        print(f"   Result size: {len(result)} chars")
        print(f"   Efficiency: {len(result)/target*100:.1f}% of target")
        print(f"   Preview:\n{result[:200]}...")
        print("-" * 50)
    
    # Test the full compress_file_intelligently function
    print("\n\n🔍 TESTING compress_file_intelligently")
    print("=" * 70)
    
    large_content = test_content + "\n# Extra content\n" + "x" * 50000
    
    test_cases = [
        (2000, 25.0),  # Core file scenario
        (1000, 50.0),  # Important file
        (500, 100.0),  # Medium file
        (100, 500.0),  # Low importance file
    ]
    
    for target_size, compression_ratio in test_cases:
        print(f"\n📊 Target: {target_size} chars, Ratio: {compression_ratio:.1f}x")
        result = framework.compress_file_intelligently(large_content, target_size, compression_ratio)
        print(f"   Result size: {len(result)} chars")
        print(f"   Efficiency: {len(result)/target_size*100:.1f}% of target")
        print(f"   Preview:\n{result[:200]}...")

if __name__ == "__main__":
    test_preserve()
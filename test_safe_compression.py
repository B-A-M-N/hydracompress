#!/usr/bin/env python3
"""
Test that compression is now SAFE and preserves content
Should see max 2x compression, not 298x!
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress
from core.safe_compression import compress_safely
from core.decompression_for_llm import decompress_for_llm

def test_safe_compression():
    """Test that compression preserves content for LLM"""
    
    print("=" * 80)
    print("🧪 TESTING SAFE COMPRESSION LIMITS")
    print("=" * 80)
    
    # Test content - Python code that was getting 298x compression!
    test_code = '''
class HydraCompress:
    """
    This is a test class with real code structure
    Previously this would compress to just pattern references
    """
    
    def __init__(self):
        self.compression_ratio = 1.0
        self.patterns = {}
        
    def compress(self, content):
        # This method should remain readable
        # Not become @p1 @p2 @p3
        result = self.process(content)
        return result
        
    def process(self, data):
        # Process the data
        processed = data.strip()
        return processed
''' * 5  # Repeat to create more content
    
    print(f"\n📄 Test Code Size: {len(test_code)} chars")
    print("-" * 40)
    
    # Test 1: Safe compression mode
    print("\n1️⃣ SAFE COMPRESSION MODE:")
    safe_result = compress_safely(test_code, "test.py")
    
    print(f"   Original: {safe_result['original_size']} chars")
    print(f"   Compressed: {safe_result['compressed_size']} chars")
    print(f"   Ratio: {safe_result['compression_ratio']:.2f}x")
    print(f"   Content Retained: {safe_result['content_retained']:.1%}")
    
    if safe_result['compression_ratio'] > 2.0:
        print("   ❌ FAIL: Compression exceeds 2x limit!")
    else:
        print("   ✅ PASS: Compression within safe limits")
    
    # Test 2: Regular HydraCompress with new limits
    print("\n2️⃣ HYDRACOMPRESS WITH EMERGENCY LIMITS:")
    hydra = HydraCompress(enable_integrated_features=False)  # Disable features that cause issues
    
    result = hydra.compress(test_code, filename="test.py")
    
    print(f"   Original: {result['original_size']} chars")
    print(f"   Compressed: {result['compressed_size']} chars")
    print(f"   Ratio: {result['compression_ratio']:.2f}x")
    print(f"   Syntactic Fidelity: {result.get('fidelity', {}).get('syntactic', 0):.1%}")
    
    if result['compression_ratio'] > 2.0:
        print("   ❌ FAIL: Compression still exceeds 2x limit!")
        print(f"   ERROR: This would destroy {(1 - 1/result['compression_ratio'])*100:.0f}% of content!")
    else:
        print("   ✅ PASS: Compression within safe limits")
    
    # Test 3: Check what compressed content looks like
    print("\n3️⃣ COMPRESSED CONTENT ANALYSIS:")
    compressed = result.get('compressed', '')[:200]  # First 200 chars
    
    # Check for pattern references
    if '@p' in compressed or '@pattern' in compressed:
        print("   ⚠️ WARNING: Found pattern references in compressed content")
        print(f"   Preview: {compressed[:100]}...")
        
        # Test decompression
        print("\n4️⃣ TESTING DECOMPRESSION FOR LLM:")
        decompressed = decompress_for_llm(result)
        print(f"   Decompressed size: {len(decompressed)} chars")
        
        if 'class HydraCompress' in decompressed:
            print("   ✅ Code structure preserved after decompression")
        else:
            print("   ❌ Code structure lost!")
    else:
        print("   ✅ No pattern references - content preserved")
        if 'class HydraCompress' in compressed:
            print("   ✅ Code structure visible in compressed content")
        else:
            print("   ⚠️ Code structure may be altered")
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 SUMMARY:")
    print("-" * 40)
    
    if result['compression_ratio'] <= 2.0:
        print("✅ COMPRESSION IS NOW SAFE!")
        print(f"   Max ratio: {result['compression_ratio']:.2f}x (was 298x!)")
        print(f"   Content preserved: {(result['compressed_size']/result['original_size'])*100:.0f}% (was 0.3%!)")
        print("   LLM will receive actual code, not empty patterns")
    else:
        print("❌ COMPRESSION STILL TOO AGGRESSIVE!")
        print(f"   Current ratio: {result['compression_ratio']:.2f}x")
        print("   Need to further limit compression")
        print("   Check if emergency limits are being applied")
    
    print("=" * 80)

if __name__ == "__main__":
    test_safe_compression()
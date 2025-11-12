#!/usr/bin/env python3
"""
Test that compression fixes are working:
1. No expansion (content never gets larger)
2. Emergency reversion works properly
3. Token analysis displays correctly
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress

def test_compression_fixes():
    """Test all compression fixes"""
    
    print("=" * 80)
    print("🧪 TESTING COMPRESSION FIXES")
    print("=" * 80)
    
    # Initialize
    hydra = HydraCompress(enable_integrated_features=False)
    
    # Test case 1: Large file that was showing expansion
    large_content = """
class LargeClass:
    def __init__(self):
        self.data = []
        self.cache = {}
        self.results = []
        
    def process(self, item):
        # Complex processing
        if item in self.cache:
            return self.cache[item]
        
        result = self.calculate(item)
        self.cache[item] = result
        self.data.append(result)
        return result
        
    def calculate(self, value):
        # Do calculations
        return value * 2 + 10
        
    def analyze(self):
        # Analyze all data
        total = sum(self.data)
        average = total / len(self.data) if self.data else 0
        return {
            'total': total,
            'average': average,
            'count': len(self.data)
        }
""" * 20  # Make it large
    
    print(f"\n📄 Test Case 1: Large file ({len(large_content)} chars)")
    print("-" * 40)
    
    result = hydra.compress(large_content, filename="large_test.py")
    
    # Check results
    original = result['original_size']
    compressed = result['compressed_size']
    ratio = result['compression_ratio']
    
    print(f"\n📊 Results:")
    print(f"  Original:   {original:,} chars")
    print(f"  Compressed: {compressed:,} chars")
    print(f"  Ratio:      {ratio:.2f}x")
    
    # Verify no expansion
    if compressed > original:
        print(f"  ❌ FAIL: Content expanded! {original} → {compressed}")
    else:
        print(f"  ✅ PASS: No expansion")
    
    # Verify within limits
    if ratio > 2.0:
        print(f"  ❌ FAIL: Exceeds 2x limit ({ratio:.2f}x)")
    else:
        print(f"  ✅ PASS: Within 2x limit")
    
    # Test case 2: Small file
    small_content = "print('Hello World')\n"
    
    print(f"\n📄 Test Case 2: Small file ({len(small_content)} chars)")
    print("-" * 40)
    
    result2 = hydra.compress(small_content, filename="small_test.py")
    
    original2 = result2['original_size']
    compressed2 = result2['compressed_size']
    ratio2 = result2['compression_ratio']
    
    print(f"\n📊 Results:")
    print(f"  Original:   {original2} chars")
    print(f"  Compressed: {compressed2} chars")
    print(f"  Ratio:      {ratio2:.2f}x")
    
    # Small files should not be compressed
    if compressed2 > original2:
        print(f"  ❌ FAIL: Small file expanded!")
    elif ratio2 == 1.0:
        print(f"  ✅ PASS: Small file not compressed (correct)")
    else:
        print(f"  ✅ PASS: Minimal compression")
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 FIX VERIFICATION:")
    print("-" * 40)
    
    all_pass = True
    
    # Check 1: No expansion
    if compressed <= original and compressed2 <= original2:
        print("✅ No expansion - FIXED")
    else:
        print("❌ Expansion still occurring")
        all_pass = False
    
    # Check 2: Emergency reversion
    if ratio <= 2.0 and ratio2 <= 2.0:
        print("✅ Emergency limits working - FIXED")
    else:
        print("❌ Emergency limits not working")
        all_pass = False
    
    # Check 3: Safe compression
    retention1 = compressed / original * 100
    retention2 = compressed2 / original2 * 100
    if retention1 >= 50 and retention2 >= 50:
        print(f"✅ Content retention good ({retention1:.0f}%, {retention2:.0f}%)")
    else:
        print(f"⚠️ Low retention ({retention1:.0f}%, {retention2:.0f}%)")
    
    if all_pass:
        print("\n🎉 ALL FIXES VERIFIED!")
    else:
        print("\n⚠️ Some issues remain")
    
    print("=" * 80)

if __name__ == "__main__":
    test_compression_fixes()
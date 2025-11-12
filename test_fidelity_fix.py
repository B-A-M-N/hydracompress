#!/usr/bin/env python3
"""
Test that fidelity is now REAL and enforced properly
Should see 75% minimum content retention for syntactic fidelity
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress

def test_fidelity():
    """Test that fidelity is based on real content retention"""
    
    print("=" * 80)
    print("🧪 TESTING REAL FIDELITY ENFORCEMENT")
    print("=" * 80)
    
    # Test content that compresses aggressively
    test_code = """
def process_data():
    # Process data
    result = []
    for i in range(100):
        result.append(i)
    return result

def analyze_data():
    # Analyze data
    data = process_data()
    total = sum(data)
    return total
""" * 10  # Repeat to test compression
    
    print(f"\n📄 Test Code: {len(test_code)} chars")
    print("-" * 40)
    
    # Compress
    print("\n⚙️ Compressing with REAL fidelity enforcement...")
    hydra = HydraCompress(enable_integrated_features=False)
    result = hydra.compress(test_code, filename="test_fidelity.py")
    
    # Check results
    print("\n" + "=" * 80)
    print("📊 FIDELITY RESULTS")
    print("=" * 80)
    
    original = result['original_size']
    compressed = result['compressed_size']
    ratio = result['compression_ratio']
    retention = compressed / original * 100
    
    print(f"\n📏 SIZE:")
    print(f"  Original:   {original:,} chars")
    print(f"  Compressed: {compressed:,} chars")
    print(f"  Ratio:      {ratio:.2f}x")
    print(f"  Retention:  {retention:.1f}%")
    
    # Check fidelity scores
    if 'fidelity' in result:
        print(f"\n🎯 FIDELITY SCORES:")
        fidelity = result['fidelity']
        syntactic = fidelity.get('syntactic', 0) * 100
        semantic = fidelity.get('semantic', 0) * 100
        functional = fidelity.get('functional', 0) * 100
        
        print(f"  Syntactic:  {syntactic:.1f}% (should match retention: {retention:.1f}%)")
        print(f"  Semantic:   {semantic:.1f}%")
        print(f"  Functional: {functional:.1f}%")
        
        # Verify syntactic matches retention
        if abs(syntactic - retention) < 1:
            print("  ✅ Syntactic fidelity matches content retention (REAL)")
        else:
            print(f"  ❌ Syntactic ({syntactic:.1f}%) doesn't match retention ({retention:.1f}%)")
    
    # Check enforcement
    print(f"\n⚔️ ENFORCEMENT CHECK:")
    if retention >= 75:
        print(f"  ✅ Content retention {retention:.1f}% >= 75% (minimum for syntactic fidelity)")
    elif ratio == 1.0:
        print(f"  ✅ Compression rejected, original used (correct enforcement)")
    else:
        print(f"  ❌ FAIL: Only {retention:.1f}% retained but compression wasn't rejected!")
    
    # Test aggressive compression
    print("\n" + "=" * 80)
    print("📄 Test 2: Very repetitive content (should compress more)")
    print("-" * 40)
    
    repetitive = "x = 1\ny = 2\nz = 3\n" * 100
    result2 = hydra.compress(repetitive, filename="repetitive.py")
    
    retention2 = result2['compressed_size'] / result2['original_size'] * 100
    print(f"\n  Original:   {result2['original_size']:,} chars")
    print(f"  Compressed: {result2['compressed_size']:,} chars")
    print(f"  Retention:  {retention2:.1f}%")
    
    if retention2 >= 75 or result2['compression_ratio'] == 1.0:
        print(f"  ✅ Fidelity enforced properly")
    else:
        print(f"  ❌ Should have preserved 75% or reverted!")
    
    # Summary
    print("\n" + "=" * 80)
    print("🎯 FIDELITY FIX VERIFICATION:")
    print("-" * 40)
    
    if retention >= 75 or ratio == 1.0:
        print("✅ Fidelity is now REAL and ENFORCED!")
        print("   - Based on actual content retention")
        print("   - Minimum 75% retention for syntactic fidelity")
        print("   - Reverts to original if can't meet target")
    else:
        print("❌ Fidelity enforcement needs more work")
    
    print("=" * 80)

if __name__ == "__main__":
    test_fidelity()
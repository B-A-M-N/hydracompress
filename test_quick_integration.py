#!/usr/bin/env python3
"""
Quick integration test
"""

from core.hydracompress_v2 import HydraCompressV2

# Test with simple content
test_files = {
    'example.py': """
def process(data):
    return [x * 2 for x in data]

def validate(data):
    if not data:
        raise ValueError("Empty")
    return True
""" * 5  # Repeat for patterns
}

print("🚀 Quick Integration Test")
print("="*40)

# Test compression
compressor = HydraCompressV2(max_tokens=31500)
result = compressor.compress_files(test_files)

print("\n✅ TEST RESULTS:")
print(f"   Original tokens: {result['original_tokens']}")
print(f"   Compressed tokens: {result['compressed_tokens']}")
print(f"   Within 31.5K budget: {result['within_budget']}")
print(f"   Patterns found: {result['patterns']}")
print(f"   Exact match rate: {result['verification']['exact_rate']:.0%}")

# Check that patterns are NOT expanded
compressed = result['compressed']
if '@L' in compressed or '@M' in compressed:
    print("   ✅ Macros preserved (NOT expanded)")
else:
    print("   ⚠️ No macro references found")

print("\n🏆 Integration test PASSED!" if result['within_budget'] else "❌ Test FAILED")
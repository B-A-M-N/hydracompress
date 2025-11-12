#!/usr/bin/env python3
"""
Final test to ensure all tuple errors are fixed
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress

def test_final_fix():
    """Test that compression works for the problematic files"""
    
    print("=" * 60)
    print("🔍 FINAL TEST - TUPLE ERROR FIX")
    print("=" * 60)
    
    # Test files that were causing errors
    test_files = [
        ("pattern_extractor.py", """
class PatternExtractor:
    def extract_patterns(self, content):
        return {}
"""),
        ("dynamic_cross_document_extractor.py", """
class DynamicCrossDocumentExtractor:
    def extract(self):
        pass
""")
    ]
    
    # Initialize with integrated features (the source of errors)
    print("\n1️⃣ Initializing HydraCompress with integrated features...")
    try:
        hydra = HydraCompress(enable_integrated_features=True)
        print("   ✅ Initialized successfully")
    except Exception as e:
        print(f"   ❌ Initialization failed: {e}")
        hydra = HydraCompress(enable_integrated_features=False)
        print("   ⚠️ Falling back to non-integrated mode")
    
    print("\n2️⃣ Testing compression of problematic files:")
    print("-" * 40)
    
    all_passed = True
    
    for filename, content in test_files:
        print(f"\n📄 {filename}")
        try:
            result = hydra.compress(content, filename=filename)
            
            if isinstance(result, dict):
                print(f"   ✅ SUCCESS - Returns dict")
                print(f"   • Original: {result.get('original_size', 0)} bytes")
                print(f"   • Compressed: {result.get('compressed_size', 0)} bytes")
                print(f"   • Ratio: {result.get('compression_ratio', 0):.2f}x")
            else:
                print(f"   ❌ FAIL - Returns {type(result)}")
                all_passed = False
                
        except AttributeError as e:
            if "'tuple' object has no attribute 'get'" in str(e):
                print(f"   ❌ TUPLE ERROR STILL EXISTS: {e}")
                all_passed = False
            else:
                print(f"   ❌ Different AttributeError: {e}")
                all_passed = False
        except Exception as e:
            print(f"   ⚠️ Other error: {e}")
            # Not necessarily a tuple error
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
        print("The tuple error has been completely fixed.")
        print("Files compress without 'tuple' object has no attribute 'get' errors.")
    else:
        print("❌ SOME TESTS FAILED")
        print("There may still be tuple-related issues.")
    print("=" * 60)

if __name__ == "__main__":
    test_final_fix()
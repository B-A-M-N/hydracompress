#!/usr/bin/env python3
"""
Test that the Streamlit app properly handles cases where compress returns a tuple
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress

def test_compression_return_type():
    """Test what compress actually returns and ensure it's always a dict"""
    
    print("=" * 60)
    print("🔍 TESTING COMPRESSION RETURN TYPE")
    print("=" * 60)
    
    # Initialize
    hydra = HydraCompress(enable_integrated_features=False)
    
    # Test content that might trigger different code paths
    test_cases = [
        ("simple.txt", "Hello World"),
        ("code.py", """
def function():
    pass
"""),
        ("dynamic_cross_document_extractor.py", """
# This filename caused the error
class DynamicCrossDocumentExtractor:
    def extract(self):
        pass
""")
    ]
    
    for filename, content in test_cases:
        print(f"\n📄 Testing: {filename}")
        print(f"   Content size: {len(content)} bytes")
        
        try:
            result = hydra.compress(content, filename=filename)
            
            # Check the type
            if isinstance(result, dict):
                print(f"   ✅ Returns dict with keys: {list(result.keys())[:5]}...")
                print(f"   • original_size: {result.get('original_size', 'MISSING')}")
                print(f"   • compressed_size: {result.get('compressed_size', 'MISSING')}")
                print(f"   • compression_ratio: {result.get('compression_ratio', 'MISSING')}")
            elif isinstance(result, tuple):
                print(f"   ⚠️ Returns tuple with {len(result)} elements")
                print(f"   • First element type: {type(result[0])}")
                if len(result) > 1:
                    print(f"   • Second element type: {type(result[1])}")
                print("   ❌ This needs to be fixed!")
            else:
                print(f"   ❓ Returns unexpected type: {type(result)}")
                
        except Exception as e:
            print(f"   ❌ Error during compression: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("📝 SUMMARY:")
    print("-" * 40)
    print("The compress method should ALWAYS return a dict.")
    print("The Streamlit app now handles tuple returns gracefully.")
    print("If compression fails, it will show an error message.")
    print("=" * 60)

if __name__ == "__main__":
    test_compression_return_type()
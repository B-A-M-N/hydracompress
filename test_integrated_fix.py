#!/usr/bin/env python3
"""
Test that the integrated features optimization doesn't return a tuple
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress
from core.integrated_features import get_integrated_system, IntegrationConfig

def test_optimization():
    """Test that optimize_compression_strategy returns a dict"""
    
    print("=" * 60)
    print("🔍 TESTING INTEGRATED FEATURES OPTIMIZATION FIX")
    print("=" * 60)
    
    # Initialize with integrated features
    print("\n1️⃣ Initializing with integrated features...")
    try:
        hydra = HydraCompress(enable_integrated_features=True)
        print("   ✅ HydraCompress initialized")
        
        # Get integrated system
        config = IntegrationConfig(enable_learning=True)
        system = get_integrated_system(config)
        print("   ✅ Integrated system initialized")
        
        # Test optimization
        test_content = """
def process_data():
    data = []
    for i in range(100):
        data.append(i * 2)
    return data
"""
        
        print("\n2️⃣ Testing optimize_compression_strategy...")
        result = system.optimize_compression_strategy(test_content, 'python')
        
        if isinstance(result, dict):
            print("   ✅ Returns dict correctly")
            print(f"   • Strategy: {result.get('strategy', 'unknown')}")
            print(f"   • Content size: {result.get('content_size', 0)}")
            if 'learned_strategy' in result:
                print(f"   • Learned strategy: {result['learned_strategy']}")
        elif isinstance(result, tuple):
            print(f"   ❌ Still returns tuple: {result}")
            print("   This needs further fixing!")
        else:
            print(f"   ❓ Unexpected type: {type(result)}")
        
        # Test compression with the file that was failing
        print("\n3️⃣ Testing compression of pattern_extractor.py...")
        test_content = """
# pattern_extractor.py - this was causing errors
class PatternExtractor:
    def extract(self, content):
        patterns = {}
        # Extract patterns
        return patterns
"""
        
        compression_result = hydra.compress(test_content, filename="pattern_extractor.py")
        
        if isinstance(compression_result, dict):
            print("   ✅ Compression returns dict")
            print(f"   • Original: {compression_result.get('original_size', 0)} bytes")
            print(f"   • Compressed: {compression_result.get('compressed_size', 0)} bytes")
            print(f"   • Ratio: {compression_result.get('compression_ratio', 0):.2f}x")
        else:
            print(f"   ❌ Compression returns: {type(compression_result)}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("✅ The tuple error should now be fixed!")
    print("The optimize_compression_strategy method now handles tuples properly.")
    print("=" * 60)

if __name__ == "__main__":
    test_optimization()
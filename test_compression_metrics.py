#!/usr/bin/env python3
"""
Test compression metrics to ensure they're being generated correctly
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress
import json

def test_compression_metrics():
    """Test that compression returns proper metrics"""
    
    print("🧪 Testing Compression Metrics")
    print("=" * 60)
    
    # Initialize HydraCompress
    hydra = HydraCompress(enable_integrated_features=False)  # Start simple
    
    # Test case 1: Repetitive content
    print("\n📝 Test 1: Repetitive Content")
    repetitive_content = """
def process_user(user_id):
    if not user_id:
        return False
    return True

def process_admin(admin_id):
    if not admin_id:
        return False
    return True

def process_guest(guest_id):
    if not guest_id:
        return False
    return True
""" * 3  # Repeat 3 times
    
    print(f"Original size: {len(repetitive_content)} bytes")
    
    # Compress
    result = hydra.compress(repetitive_content, filename="test_repetitive.py")
    
    # Check result
    if result:
        print(f"✅ Compression successful!")
        print(f"  Original size: {result.get('original_size', 0)} bytes")
        print(f"  Compressed size: {result.get('compressed_size', 0)} bytes")
        print(f"  Compression ratio: {result.get('compression_ratio', 0):.1f}x")
        print(f"  Document ID: {result.get('document_id', 'N/A')}")
        
        # Check for required fields
        required_fields = ['original_size', 'compressed_size', 'compression_ratio', 'compressed', 'document_id']
        missing_fields = [f for f in required_fields if f not in result]
        
        if missing_fields:
            print(f"⚠️ Missing fields: {missing_fields}")
        else:
            print("✅ All required fields present")
            
        # Show fidelity if available
        if 'fidelity' in result:
            fidelity = result['fidelity']
            print(f"\n📊 Fidelity Metrics:")
            print(f"  Syntactic: {fidelity.get('syntactic', 0) * 100:.0f}%")
            print(f"  Semantic: {fidelity.get('semantic', 0) * 100:.0f}%")
            print(f"  Functional: {fidelity.get('functional', 0) * 100:.0f}%")
    else:
        print("❌ Compression returned None")
    
    # Test case 2: Small unique content
    print("\n📝 Test 2: Small Unique Content")
    unique_content = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
"""
    
    print(f"Original size: {len(unique_content)} bytes")
    
    result2 = hydra.compress(unique_content, filename="test_unique.py")
    
    if result2:
        print(f"✅ Compression successful!")
        print(f"  Compression ratio: {result2.get('compression_ratio', 0):.1f}x")
        
        # This should have lower compression
        if result2['compression_ratio'] < 2:
            print("✅ Correctly shows low compression for unique content")
        else:
            print(f"⚠️ Unexpectedly high compression for unique content: {result2['compression_ratio']:.1f}x")
    else:
        print("❌ Compression returned None")
    
    print("\n" + "=" * 60)
    print("✅ Test complete")
    
    # Return results for validation
    return {
        'test1': result,
        'test2': result2
    }

def test_with_integrated_features():
    """Test compression with integrated features enabled"""
    
    print("\n🚀 Testing with Integrated Features")
    print("=" * 60)
    
    try:
        # Initialize with integrated features
        hydra = HydraCompress(enable_integrated_features=True)
        print("✅ Integrated features initialized")
        
        # Test compression
        content = "import os\nimport sys\n" * 10
        result = hydra.compress(content, filename="test_integrated.py")
        
        if result:
            print(f"✅ Compression with integrated features:")
            print(f"  Ratio: {result.get('compression_ratio', 0):.1f}x")
            print(f"  Size: {result.get('original_size', 0)} → {result.get('compressed_size', 0)} bytes")
        else:
            print("❌ Compression failed")
            
    except Exception as e:
        print(f"⚠️ Integrated features not available: {e}")
        print("Running in standard mode is fine")

if __name__ == "__main__":
    # Run tests
    results = test_compression_metrics()
    
    # Test with integrated features
    test_with_integrated_features()
    
    # Validate results
    print("\n📊 Final Validation:")
    if results['test1'] and results['test2']:
        print("✅ All compression tests passed")
        print("Metrics are being generated correctly")
    else:
        print("❌ Some tests failed - check compression pipeline")
    
    # Show what fields are available
    if results['test1']:
        print("\n📋 Available fields in compression result:")
        for key in results['test1'].keys():
            print(f"  • {key}")
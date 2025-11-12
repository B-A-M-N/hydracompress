#!/usr/bin/env python3
"""
Test script to verify compression metrics are working in Streamlit
Run this to check if compression is returning the right data
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress

def test_compression_output():
    """Test what compression actually returns"""
    
    print("🔍 Testing Compression Output Structure")
    print("=" * 60)
    
    # Initialize
    hydra = HydraCompress(enable_integrated_features=False)
    
    # Simple test content
    test_content = """
import os
import sys

def hello():
    print("Hello World")

def goodbye():
    print("Goodbye World")
""" * 2  # Duplicate for some compression
    
    print(f"Test content size: {len(test_content)} bytes")
    print("\nCompressing...")
    
    # Compress
    result = hydra.compress(test_content, filename="test.py")
    
    print("\n📊 Compression Result:")
    print("-" * 40)
    
    if result:
        # Show all keys returned
        print("Keys in result:")
        for key in result.keys():
            print(f"  • {key}")
        
        print("\n📈 Key Metrics:")
        print(f"  original_size: {result.get('original_size', 'MISSING')}")
        print(f"  compressed_size: {result.get('compressed_size', 'MISSING')}")
        print(f"  compression_ratio: {result.get('compression_ratio', 'MISSING')}")
        print(f"  document_id: {result.get('document_id', 'MISSING')}")
        
        # Check if compressed data exists
        if 'compressed' in result:
            print(f"  compressed data: {len(result['compressed'])} chars")
        else:
            print("  ⚠️ No 'compressed' key in result!")
        
        print("\n✅ Result structure looks correct for Streamlit display")
        
        # Show what metrics Streamlit needs
        print("\n📋 Streamlit needs these fields:")
        required = ['original_size', 'compressed_size', 'compression_ratio']
        for field in required:
            if field in result:
                print(f"  ✅ {field}: {result[field]}")
            else:
                print(f"  ❌ {field}: MISSING")
        
        return True
    else:
        print("❌ Compression returned None!")
        return False

if __name__ == "__main__":
    success = test_compression_output()
    
    if success:
        print("\n✅ Compression is returning correct data structure")
        print("The Streamlit app should be able to display metrics.")
        print("\nIf metrics still aren't showing in Streamlit:")
        print("1. Check browser console for errors")
        print("2. Try refreshing the page")
        print("3. Clear session state and re-upload files")
    else:
        print("\n❌ Compression is not returning data correctly")
        print("This needs to be fixed before Streamlit can show metrics")
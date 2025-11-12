#!/usr/bin/env python3
"""Test that compression works after fixing PatternExtractorV2"""

import sys
import os

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from core.hydracompress import HydraCompress

def test_compression():
    """Test basic compression functionality"""
    
    print("Testing HydraCompress after fix...")
    
    # Initialize
    compressor = HydraCompress()
    
    # Test content
    test_code = """
def process_user(user_id):
    if not user_id:
        raise ValueError("user_id is required")
    user = database.get_user(user_id)
    if not user:
        raise ValueError("User not found")
    return user

def process_order(order_id):
    if not order_id:
        raise ValueError("order_id is required")
    order = database.get_order(order_id)
    if not order:
        raise ValueError("Order not found")
    return order

def process_product(product_id):
    if not product_id:
        raise ValueError("product_id is required")
    product = database.get_product(product_id)
    if not product:
        raise ValueError("Product not found")
    return product
"""
    
    print(f"\nOriginal size: {len(test_code)} chars")
    
    try:
        # Compress
        result = compressor.compress(test_code, filename="test.py")
        
        print(f"✅ Compression successful!")
        print(f"Compressed size: {result['compressed_size']} chars")
        print(f"Compression ratio: {result['compression_ratio']:.1f}x")
        
        # Test decompression using document_id
        decompressed = compressor.decompress(result['document_id'])
        
        if decompressed.strip() == test_code.strip():
            print("✅ Decompression successful - content matches!")
        else:
            print("⚠️ Decompression mismatch")
            print(f"Original length: {len(test_code)}")
            print(f"Decompressed length: {len(decompressed)}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_compression()
#!/usr/bin/env python3
"""
Test Backend Compression Metrics Display
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Test the compression function directly
try:
    from core.hydracompress import HydraCompress
    
    print("🧪 TESTING BACKEND COMPRESSION METRICS")
    print("=" * 60)
    
    # Create HydraCompress instance
    hydra = HydraCompress()
    
    # Test with a sample file
    test_content = """
import os
import sys
from typing import Dict, List

def process_data(data):
    result = []
    for item in data:
        if item > 0:
            result.append(item * 2)
    return result

def analyze_data(data):
    result = []
    for item in data:
        if item > 0:
            result.append(item * 3)
    return result

class DataProcessor:
    def __init__(self):
        self.data = []
    
    def process(self):
        return process_data(self.data)

# Duplicate the function to create patterns
def process_data(data):
    result = []
    for item in data:
        if item > 0:
            result.append(item * 2)
    return result

def analyze_data(data):
    result = []
    for item in data:
        if item > 0:
            result.append(item * 3)
    return result
""" * 3  # Triple for more patterns
    
    print(f"Test content: {len(test_content):,} chars")
    print("Compressing...")
    
    # Compress the content
    result = hydra.compress(test_content, filename="test_metrics.py")
    
    print("\n✅ Compression completed!")
    print(f"Result type: {type(result)}")
    print(f"Result keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
    
    if isinstance(result, dict):
        print(f"\nResult summary:")
        print(f"  Original: {result.get('original_size', 0):,} chars")
        print(f"  Compressed: {result.get('compressed_size', 0):,} chars")
        print(f"  Ratio: {result.get('compression_ratio', 1.0):.1f}x")
        
        if 'method' in result:
            print(f"  Method: {result['method']}")
        if 'patterns' in result:
            print(f"  Patterns: {len(result['patterns'])}")

except ImportError as e:
    print(f"❌ Import failed: {e}")
    print("Core modules may not be available")

except Exception as e:
    print(f"❌ Test failed: {e}")
    import traceback
    traceback.print_exc()

print("\n📋 NOTE: Look for compression metrics in the output above!")
print("They should appear as detailed formatted output with:")
print("  - Character compression stats")
print("  - Token compression stats") 
print("  - Method and pattern information")
print("  - Performance indicators")
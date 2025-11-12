#!/usr/bin/env python3
"""
Test that the UI properly updates when files are uploaded
Run this after starting the Streamlit app
"""

import time
import sys
import os

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

print("📋 UI Update Fixes Applied:")
print("-" * 50)
print("✅ Added st.rerun() after files are processed")
print("✅ Added file counter to track uploads")
print("✅ Added refresh button for manual refresh")
print("✅ File count shown in tab label")
print("✅ Added average compression metric")
print("✅ Improved file table with index numbers")
print("✅ Added document_id tracking for decompression")
print("-" * 50)

print("\n🧪 To test the fixes:")
print("1. Run: streamlit run standalone_app.py")
print("2. Go to 'Upload & Compress' tab")
print("3. Upload some Python files")
print("4. Files should appear immediately in the table")
print("5. Compression metrics should be visible")
print("6. File count should update in tab label")
print("7. Average compression should show in header")

print("\n📊 Expected behavior:")
print("• Files appear immediately after upload")
print("• No need to manually refresh")
print("• Compression happens automatically")
print("• Metrics update in real-time")

print("\n🔍 Debug tips if files don't show:")
print("• Check browser console for errors")
print("• Try the manual refresh button")
print("• Check terminal for compression errors")
print("• Verify Redis is running for storage")

# Create sample files for testing
sample_files = {
    "sample_repetitive.py": """
def validate_user(user_id):
    if not user_id:
        raise ValueError("user_id required")
    return True

def validate_order(order_id):
    if not order_id:
        raise ValueError("order_id required")
    return True

def validate_product(product_id):
    if not product_id:
        raise ValueError("product_id required")
    return True
""" * 3,  # Repeat for better compression

    "sample_mixed.py": """
import json
import logging
from typing import Dict, List

class DataProcessor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.data = []
    
    def process(self, item: Dict) -> Dict:
        # Process the item
        result = {'status': 'processed'}
        result.update(item)
        return result
    
    def batch_process(self, items: List[Dict]) -> List[Dict]:
        return [self.process(item) for item in items]
""",

    "sample_small.py": """
def hello():
    return "Hello, HydraCompress!"
"""
}

# Save sample files
print("\n📁 Creating sample test files:")
for filename, content in sample_files.items():
    filepath = f"/tmp/{filename}"
    with open(filepath, 'w') as f:
        f.write(content)
    print(f"   ✅ Created {filepath} ({len(content)} bytes)")

print("\n✨ Test files ready at /tmp/")
print("   Upload these files to test compression!")
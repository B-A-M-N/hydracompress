#!/usr/bin/env python3
"""
Test what monoscript is actually generated
"""

import asyncio
from pathlib import Path
from core.generation_optimized_compression import TaskOptimizedCompression
from core.import_deduplicator import ImportDeduplicator

async def test_monoscript():
    # Create some test files
    test_files = {
        'main.py': '''
import os
import sys

class MainApp:
    def __init__(self):
        self.data = []
    
    def process(self, item):
        return {'actual_code': item, 'processed': True}
    
    def run(self):
        result = self.process("test")
        print(result['actual_code'])
        return result
''',
        'utils.py': '''
import json

def load_config():
    return {"setting": "value"}

def save_data(data):
    with open("output.json", "w") as f:
        json.dump(data, f)
''',
        'models.py': '''
class DataModel:
    def __init__(self, name):
        self.name = name
        self.items = []
    
    def add_item(self, item):
        self.items.append(item)
    
    def get_items(self):
        return self.items
'''
    }
    
    print("="*60)
    print("TESTING MONOSCRIPT GENERATION")
    print("="*60)
    
    # Compress files
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate a monoscript', test_files)
    
    print(f"\n📊 Compression complete")
    print(f"   Has content_blocks: {hasattr(result, 'content_blocks')}")
    
    if hasattr(result, 'content_blocks'):
        # Build monoscript
        deduplicator = ImportDeduplicator()
        monoscript_files = {}
        
        for block in result.content_blocks:
            if block.get('id') != '__imports__':
                file_id = block.get('id', 'unknown')
                monoscript_files[file_id] = block.get('compressed', '')
        
        monoscript = deduplicator.build_monoscript(monoscript_files, apply_patterns=False)
        
        print(f"\n📝 Generated monoscript:")
        print(f"   Files included: {len(monoscript_files)}")
        print(f"   Monoscript size: {len(monoscript)} chars")
        
        print(f"\n📜 MONOSCRIPT CONTENT:")
        print("="*60)
        print(monoscript)
        print("="*60)
        
        # Check for problematic content
        if "obj['actual_code']" in monoscript or 'actual_code' in monoscript:
            print(f"\n✅ Found 'actual_code' in monoscript - this is CORRECT")
            print("   (It's part of the original code being compressed)")
        else:
            print(f"\n❌ 'actual_code' NOT found - original code may be lost")
        
        # Check what's actually there
        if len(monoscript) < 100:
            print(f"\n⚠️ WARNING: Monoscript is very small!")
            print(f"Something is wrong with compression/generation")
        elif 'class' in monoscript and 'def' in monoscript:
            print(f"\n✅ Monoscript contains class and function definitions")
        else:
            print(f"\n⚠️ WARNING: Monoscript may be missing code structure")

if __name__ == "__main__":
    asyncio.run(test_monoscript())
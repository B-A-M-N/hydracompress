#!/usr/bin/env python3
"""
Test what's actually in the compressed output
"""

import asyncio
from pathlib import Path
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_actual_output():
    """See what's actually in the compressed content"""
    
    # Create test files
    test_files = {
        'module1.py': '''
class DataProcessor:
    def __init__(self):
        self.data = []
    
    def process(self, item):
        return {'actual_code': item, 'processed': True}
    
    def get_results(self):
        return self.data
''',
        'module2.py': '''
def main():
    processor = DataProcessor()
    result = processor.process("test")
    print(result['actual_code'])
    return result
'''
    }
    
    print("=" * 60)
    print("TESTING ACTUAL COMPRESSED OUTPUT")
    print("=" * 60)
    
    # Compress the files
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate a feature', test_files)
    
    print(f"\n📊 COMPRESSION RESULT:")
    print(f"   Type: {type(result)}")
    print(f"   Has content_blocks: {hasattr(result, 'content_blocks')}")
    
    if hasattr(result, 'content_blocks'):
        print(f"   Number of blocks: {len(result.content_blocks)}")
        
        # Show the actual compressed content
        print("\n📝 ACTUAL COMPRESSED CONTENT:")
        print("-" * 60)
        
        for i, block in enumerate(result.content_blocks):
            print(f"\n🔍 Block {i+1} (ID: {block.get('id', 'unknown')}):")
            
            # Get the compressed content
            compressed = block.get('compressed', '')
            
            if compressed:
                print(f"   Size: {len(compressed)} chars")
                print(f"   Level: {block.get('compression_level', 'unknown')}")
                print(f"   Preview (first 500 chars):")
                print("-" * 40)
                print(compressed[:500])
                if len(compressed) > 500:
                    print("... [truncated]")
                print("-" * 40)
            else:
                print("   ⚠️ No compressed content in this block")
        
        # Build the full monoscript as it would be sent
        print("\n📜 FULL MONOSCRIPT AS SENT TO LLM:")
        print("=" * 60)
        
        # Get imports block
        imports_block = next((b for b in result.content_blocks if b.get('id') == '__imports__'), None)
        if imports_block:
            print("# IMPORTS")
            print(imports_block.get('compressed', ''))
            print()
        
        # Get all other blocks
        for block in result.content_blocks:
            if block.get('id') != '__imports__':
                print(f"# FILE: {block.get('id')}")
                print(block.get('compressed', ''))
                print()
        
        # Total size
        total_size = sum(len(b.get('compressed', '')) for b in result.content_blocks)
        print(f"\n📊 TOTAL COMPRESSED SIZE: {total_size:,} chars")
        
        # Check for the problematic text
        full_content = '\n'.join(b.get('compressed', '') for b in result.content_blocks)
        if "obj['actual_code']" in full_content:
            print("\n✅ Found 'obj[\"actual_code\"]' in compressed content - it's part of the original code!")
        else:
            print("\n❌ 'obj[\"actual_code\"]' NOT found in compressed content")
            print("   This text must be coming from the LLM's response, not the compression")

if __name__ == "__main__":
    asyncio.run(test_actual_output())
#!/usr/bin/env python3
"""
Debug smart output
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test():
    # Test with many files to trigger high compression
    test_files = {}
    for i in range(100):
        test_files[f'module_{i}.py'] = '''
class Module:
    def __init__(self):
        self.x = 1
        self.y = 2
        self.z = 3
    
    def process(self):
        return self.x + self.y + self.z
    
    def validate(self):
        return True
        
    def transform(self):
        return self.x * 2
'''
    
    print(f"Testing with {len(test_files)} files...")
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate a feature', test_files)
    
    print(f"\nResult type: {type(result)}")
    print(f"Has content blocks: {hasattr(result, 'content_blocks')}")
    if hasattr(result, 'content_blocks'):
        print(f"Number of blocks: {len(result.content_blocks)}")
        # Check compression
        total_original = sum(len(content) for content in test_files.values())
        total_compressed = sum(len(b.get('compressed', '')) for b in result.content_blocks)
        if total_compressed > 0:
            print(f"Actual compression: {total_original / total_compressed:.1f}x")

asyncio.run(test())
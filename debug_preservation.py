#!/usr/bin/env python3
"""
Debug why only 9.5% is preserved with 50 files
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def debug():
    # Create 50 files like in the test
    test_files = {}
    file_content = '''
class Module:
    def __init__(self):
        self.data = []
    
    def process(self, items):
        results = []
        for item in items:
            results.append(item)
        return results
''' * 10  # Make each file ~1000 chars
    
    for i in range(50):
        test_files[f'module_{i}.py'] = file_content
    
    print(f"Total original size: {sum(len(c) for c in test_files.values()):,} chars")
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate a feature', test_files)
    
    # Analyze results
    print(f"\nNumber of content blocks: {len(result.content_blocks)}")
    
    total_compressed = 0
    for block in result.content_blocks:
        compressed = block.get('compressed', '')
        total_compressed += len(compressed)
        
    print(f"Total compressed size: {total_compressed:,} chars")
    print(f"Preservation: {total_compressed / (50 * len(file_content)):.1%}")
    
    # Check block distribution
    by_level = {}
    for block in result.content_blocks:
        level = block.get('compression_level', 'unknown')
        by_level[level] = by_level.get(level, 0) + 1
    
    print(f"\nBlocks by compression level:")
    for level, count in by_level.items():
        print(f"  {level}: {count}")

asyncio.run(debug())
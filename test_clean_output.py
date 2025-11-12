#!/usr/bin/env python3
"""
Test that output is clean without debug messages
"""

import asyncio
import os
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_clean_output():
    # Create test files
    test_files = {}
    for i in range(5):
        test_files[f'module_{i}.py'] = f'''
class Module{i}:
    def __init__(self):
        self.data = []
    
    def process(self, items):
        results = []
        for item in items:
            results.append(item)
        return results
'''
    
    print("Testing output with DEBUG=false (clean):")
    print("-" * 40)
    
    # Ensure DEBUG is false
    os.environ['HYDRA_DEBUG'] = 'false'
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate a feature', test_files)
    
    # The output should be minimal
    print("\nTest completed. If you saw lots of debug output above, the fix didn't work.")
    print("If you only saw this message and the dashed line, it worked!")
    
    # Now test with DEBUG enabled
    print("\n" + "=" * 40)
    print("Testing output with DEBUG=true (verbose):")
    print("-" * 40)
    
    os.environ['HYDRA_DEBUG'] = 'true'
    
    # Reimport to pick up the new DEBUG setting
    import importlib
    import core.generation_optimized_compression
    importlib.reload(core.generation_optimized_compression)
    
    compressor2 = TaskOptimizedCompression()
    result2 = await compressor2.amplify_context('generate a feature', test_files)
    
    print("\nTest completed. You should have seen verbose debug output above.")

if __name__ == "__main__":
    asyncio.run(test_clean_output())
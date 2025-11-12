#!/usr/bin/env python3
"""
Test scenarios that should trigger warnings
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_pattern_warning():
    """Create files with patterns that won't expand properly"""
    print("\n" + "="*60)
    print("TEST: Pattern expansion warning")
    print("-"*60)
    
    # Create files with fake pattern references
    test_files = {
        'test.py': '''
def function1():
    # This will create a pattern reference
    @PAT1
    @PAT2
    return "test"
    
def function2():
    # Another pattern
    @PAT1
    @PAT3
    return "test2"
'''
    }
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate', test_files)
    print("\n✓ Should have shown pattern warning if any unexpanded patterns")

async def test_empty_files():
    """Test with empty files - should trigger no real code warning"""
    print("\n" + "="*60)
    print("TEST: Empty files (no real code)")
    print("-"*60)
    
    test_files = {}
    for i in range(50):
        test_files[f'empty_{i}.py'] = f'# File {i}\n# TODO: implement\npass'
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate', test_files)
    print("\n✓ Should have shown 'NO REAL CODE' warning")

async def main():
    print("TESTING WARNING SCENARIOS")
    await test_pattern_warning()
    await test_empty_files()
    print("\n" + "="*60)
    print("Tests complete")

asyncio.run(main())
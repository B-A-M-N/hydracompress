#!/usr/bin/env python3
"""
Test automatic debug output - should be quiet when everything is fine,
verbose when there are issues.
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_normal_case():
    """Test with normal files - should be quiet"""
    print("\n" + "="*60)
    print("TEST 1: Normal compression (should show minimal output)")
    print("-"*60)
    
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
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate a feature', test_files)
    
    print("\n✓ Test 1 complete - should have shown only success message")

async def test_high_compression():
    """Test with many files causing high compression - should show warning"""
    print("\n" + "="*60)
    print("TEST 2: High compression (should show warning)")
    print("-"*60)
    
    test_files = {}
    for i in range(100):  # Many files to trigger high compression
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
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate a feature', test_files)
    
    print("\n✓ Test 2 complete - should have shown high compression warning")

async def test_no_real_code():
    """Test with empty/minimal files - should show warning"""
    print("\n" + "="*60)
    print("TEST 3: No real code (should show critical warning)")
    print("-"*60)
    
    test_files = {}
    for i in range(50):
        test_files[f'module_{i}.py'] = f'# Empty module {i}'
    
    compressor = TaskOptimizedCompression()
    result = await compressor.amplify_context('generate a feature', test_files)
    
    print("\n✓ Test 3 complete - should have shown 'NO REAL CODE' warning")

async def main():
    print("AUTOMATIC DEBUG OUTPUT TESTS")
    print("Should be quiet when all is well, verbose when there are issues")
    
    await test_normal_case()
    await test_high_compression()
    await test_no_real_code()
    
    print("\n" + "="*60)
    print("ALL TESTS COMPLETE")
    print("The system should have:")
    print("  1. Been quiet for normal compression")
    print("  2. Shown warning for high compression")
    print("  3. Shown critical warning for no real code")

if __name__ == "__main__":
    asyncio.run(main())
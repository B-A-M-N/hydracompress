#!/usr/bin/env python3
"""
Test compression for all task types
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_all_tasks():
    # Create test files
    test_files = {}
    for i in range(20):
        test_files[f'module_{i}.py'] = f'''
class Module{i}:
    def __init__(self):
        self.data = []
        
    def process(self, items):
        results = []
        for item in items:
            result = item * 2
            results.append(result)
        return results
    
    def debug_info(self):
        return self.data
''' * 10  # Make files bigger

    compressor = TaskOptimizedCompression()
    
    # Test each task type
    task_queries = {
        'generate': 'generate a monoscript',
        'debug': 'debug the issue in the code',
        'troubleshoot': 'troubleshoot why the system is slow',
        'explain': 'explain how this code works',
        'analyze': 'analyze the code structure',
    }
    
    print("="*60)
    print("TESTING ALL TASK TYPES")
    print("="*60)
    
    for task_type, query in task_queries.items():
        print(f"\n📊 Task: {task_type.upper()}")
        print("-"*40)
        
        result = await compressor.amplify_context(query, test_files)
        
        # Check for patterns
        import re
        has_patterns = False
        has_real_code = False
        has_pass_statements = False
        
        if result.content_blocks:
            sample = result.content_blocks[0].get('compressed', '')
            has_patterns = bool(re.search(r'@[A-Z]+\d+|@[ML]\d+', sample))
            has_real_code = 'def ' in sample and 'return' in sample
            has_pass_statements = 'pass  # Standard' in sample
        
        print(f"   Compression: {result.amplification_factor:.1f}x")
        print(f"   Has patterns: {has_patterns}")
        print(f"   Has real code: {has_real_code}")
        print(f"   Has 'pass' placeholders: {has_pass_statements}")
        
        # Show snippet
        if result.content_blocks:
            sample = result.content_blocks[0].get('compressed', '')[:200]
            print(f"   Sample: {sample[:100]}...")

asyncio.run(test_all_tasks())

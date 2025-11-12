#!/usr/bin/env python3
"""
Test that meta-sampling is disabled for code tasks
"""

import asyncio
import re
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_no_meta_sampling():
    # Create test files
    test_files = {}
    for i in range(88):
        test_files[f'module_{i}.py'] = f'''
import os
from typing import Dict, List

class Module{i}:
    def __init__(self, config: Dict):
        self.config = config
        self.data = []
        
    def process(self, items: List) -> List:
        results = []
        for item in items:
            if isinstance(item, str):
                result = item.upper()
            else:
                result = str(item)
            results.append(result)
        return results
        
    def validate(self, data):
        if not data:
            raise ValueError("Empty data")
        return True
'''
    
    print("="*60)
    print("TESTING META-SAMPLING DISABLED FOR CODE TASKS")
    print("="*60)
    
    compressor = TaskOptimizedCompression()
    
    # Test different task types
    for task_type, query in [
        ('generate', 'generate a monitoring system'),
        ('debug', 'debug the authentication issue'),
        ('troubleshoot', 'troubleshoot the performance problem'),
        ('analyze', 'analyze the architecture')  # This one CAN use meta-sampling
    ]:
        print(f"\n{'='*60}")
        print(f"Testing: {task_type.upper()}")
        
        result = await compressor.amplify_context(query, test_files)
        
        # Check content
        all_content = ""
        for block in result.content_blocks:
            all_content += block.get('compressed', '')
        
        # Analysis
        has_real_code = 'for item in items:' in all_content or 'def ' in all_content
        has_implementation = 'results.append' in all_content or 'return ' in all_content
        pattern_count = len(re.findall(r'@[A-Z]+[0-9]+', all_content))
        
        # Count code constructs
        functions = len(re.findall(r'def \w+', all_content))
        classes = len(re.findall(r'class \w+', all_content))
        
        print(f"\n📊 Results for {task_type}:")
        print(f"   Has real code: {'✅' if has_real_code else '❌'}")
        print(f"   Has implementation: {'✅' if has_implementation else '❌'}")
        print(f"   Functions: {functions}")
        print(f"   Classes: {classes}")
        print(f"   Unexpanded patterns: {pattern_count}")
        
        # Check meta-sampling status
        meta_sampled = any('meta_sampled' in str(block.get('compression_level', '')) 
                          for block in result.content_blocks)
        
        if task_type in ['generate', 'debug', 'troubleshoot']:
            if meta_sampled:
                print(f"   ❌ ERROR: Meta-sampling active for {task_type}!")
            else:
                print(f"   ✅ Meta-sampling disabled for {task_type}")
                
            if not has_real_code:
                print(f"   ❌ ERROR: No real code for {task_type}!")
        else:
            print(f"   ℹ️ Meta-sampling allowed for {task_type}")
    
    return True

if __name__ == "__main__":
    asyncio.run(test_no_meta_sampling())
    print("\n✅ Meta-sampling control test complete!")
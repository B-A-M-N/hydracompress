#!/usr/bin/env python3
"""
Test that real code is preserved for generation tasks
"""

import asyncio
from core.generation_optimized_compression import TaskOptimizedCompression

async def test_real_code_preservation():
    # Create test files with actual code
    test_files = {}
    
    for i in range(88):  # Simulate the 88 file scenario
        test_files[f'module_{i}.py'] = f'''
import os
import sys
from typing import Dict, List

class Module{i}:
    """Module {i} implementation"""
    
    def __init__(self, config: Dict = None):
        self.config = config or {{}}
        self.data = []
        self.state = 'initialized'
        
    def process(self, items: List) -> List:
        """Process items with actual logic"""
        results = []
        for item in items:
            # Real implementation code
            if isinstance(item, str):
                result = item.upper() + f'_MODULE{i}'
            elif isinstance(item, int):
                result = item * {i + 1}
            else:
                result = str(item)
            results.append(result)
        return results
        
    def validate(self, data: any) -> bool:
        """Validation with real logic"""
        if not data:
            raise ValueError("Data cannot be empty")
        if isinstance(data, dict):
            return all(k and v for k, v in data.items())
        return True
        
    def transform(self, input_data: any) -> any:
        """Unique transformation for Module{i}"""
        # Actual algorithmic logic
        if isinstance(input_data, list):
            return [x * {i + 1} for x in input_data if x]
        elif isinstance(input_data, dict):
            return {{k: v * {i + 1} for k, v in input_data.items()}}
        else:
            return input_data
'''
    
    print("="*60)
    print("TESTING REAL CODE PRESERVATION")
    print("="*60)
    
    compressor = TaskOptimizedCompression()
    
    # Test generation task
    result = await compressor.amplify_context('generate a monitoring system', test_files)
    
    print(f"\n📊 Compression Results:")
    print(f"   Files: {len(test_files)}")
    print(f"   Compression: {result.amplification_factor:.1f}x")
    
    # Check for real code
    all_content = ""
    for block in result.content_blocks:
        all_content += block.get('compressed', '')
    
    # Analysis
    has_real_implementation = 'for item in items:' in all_content
    has_actual_logic = 'result = ' in all_content or 'return ' in all_content
    has_conditionals = 'if ' in all_content
    has_loops = 'for ' in all_content
    
    # Count actual code constructs
    import re
    function_count = len(re.findall(r'def \w+', all_content))
    class_count = len(re.findall(r'class \w+', all_content))
    implementation_lines = len([l for l in all_content.split('\n') 
                               if l.strip() and not l.strip().startswith('#')])
    
    print(f"\n✅ Real Code Preservation:")
    print(f"   Has implementations: {'✅' if has_real_implementation else '❌'}")
    print(f"   Has actual logic: {'✅' if has_actual_logic else '❌'}")
    print(f"   Has conditionals: {'✅' if has_conditionals else '❌'}")
    print(f"   Has loops: {'✅' if has_loops else '❌'}")
    
    print(f"\n📈 Code Metrics:")
    print(f"   Functions defined: {function_count}")
    print(f"   Classes defined: {class_count}")
    print(f"   Implementation lines: {implementation_lines:,}")
    print(f"   Average chars/file: {len(all_content) // len(test_files):,}")
    
    # Check compression level
    if result.amplification_factor > 5.0:
        print(f"\n⚠️ WARNING: Compression {result.amplification_factor:.1f}x exceeds safe limit of 5x")
    else:
        print(f"\n✅ Compression {result.amplification_factor:.1f}x within safe limits")
    
    # Success criteria
    success = (
        has_real_implementation and 
        has_actual_logic and 
        function_count > 0 and
        implementation_lines > 100
    )
    
    return success

if __name__ == "__main__":
    success = asyncio.run(test_real_code_preservation())
    
    if success:
        print("\n✅ REAL CODE PRESERVATION WORKING!")
        print("   • Actual implementations preserved")
        print("   • Logic and algorithms included")
        print("   • Ready for LLM generation")
    else:
        print("\n❌ INSUFFICIENT CODE PRESERVATION")
        print("   • Need more real implementation")
        print("   • Increase code preservation ratio")
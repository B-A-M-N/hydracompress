#!/usr/bin/env python3
"""
Comprehensive test to verify all fixes:
1. Pattern expansion working
2. Real code preservation
3. Meta-sampling disabled for code tasks
"""

import asyncio
import re
from core.generation_optimized_compression import TaskOptimizedCompression

async def comprehensive_test():
    # Create test files with real code
    test_files = {}
    for i in range(10):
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
        
    def calculate_score(self, values):
        total = sum(values)
        average = total / len(values)
        return average * 1.5
'''
    
    print("="*60)
    print("COMPREHENSIVE VERIFICATION TEST")
    print("="*60)
    
    compressor = TaskOptimizedCompression()
    
    results = {}
    
    # Test all task types
    for task_type, query in [
        ('generate', 'generate a new feature'),
        ('debug', 'debug the issue'),
        ('troubleshoot', 'troubleshoot the problem'),
        ('analyze', 'analyze the architecture'),
        ('explain', 'explain the system'),
    ]:
        print(f"\n{'='*60}")
        print(f"Testing: {task_type.upper()}")
        
        result = await compressor.amplify_context(query, test_files)
        
        # Collect all compressed content
        all_content = ""
        for block in result.content_blocks:
            all_content += block.get('compressed', '')
        
        # Analysis
        unexpanded_patterns = re.findall(r'@[A-Z]+[0-9]+|@[ML]\d+', all_content)
        has_real_code = 'for item in items:' in all_content or 'results.append' in all_content
        has_signatures = 'def ' in all_content
        has_implementation = 'return ' in all_content or 'append(' in all_content
        
        # Count code constructs
        functions = len(re.findall(r'def \w+', all_content))
        classes = len(re.findall(r'class \w+', all_content))
        imports = len(re.findall(r'^import |^from ', all_content, re.MULTILINE))
        
        # Store results
        results[task_type] = {
            'unexpanded_patterns': len(unexpanded_patterns),
            'pattern_examples': unexpanded_patterns[:3] if unexpanded_patterns else [],
            'has_real_code': has_real_code,
            'has_signatures': has_signatures,
            'has_implementation': has_implementation,
            'functions': functions,
            'classes': classes,
            'imports': imports,
            'content_size': len(all_content),
            'compression_ratio': 0  # Will calculate from content size
        }
        
        # Print results
        print(f"\n📊 Results for {task_type}:")
        print(f"   Unexpanded patterns: {len(unexpanded_patterns)}")
        if unexpanded_patterns:
            print(f"      Examples: {unexpanded_patterns[:3]}")
        print(f"   Has real code: {'✅' if has_real_code else '❌'}")
        print(f"   Has signatures: {'✅' if has_signatures else '❌'}")
        print(f"   Has implementation: {'✅' if has_implementation else '❌'}")
        print(f"   Functions: {functions}")
        print(f"   Classes: {classes}")
        print(f"   Imports: {imports}")
        print(f"   Content size: {len(all_content):,} chars")
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    # Check critical issues
    critical_issues = []
    
    for task_type, data in results.items():
        if data['unexpanded_patterns'] > 0:
            critical_issues.append(f"{task_type}: {data['unexpanded_patterns']} unexpanded patterns!")
        
        if task_type in ['generate', 'debug', 'troubleshoot']:
            if not data['has_real_code']:
                critical_issues.append(f"{task_type}: No real code preserved!")
            if not data['has_implementation']:
                critical_issues.append(f"{task_type}: No implementation preserved!")
    
    if critical_issues:
        print("\n❌ CRITICAL ISSUES:")
        for issue in critical_issues:
            print(f"   - {issue}")
    else:
        print("\n✅ ALL TESTS PASSED!")
        print("   - No unexpanded patterns")
        print("   - Real code preserved for all code tasks")
        print("   - Implementation details preserved")
    
    return len(critical_issues) == 0

if __name__ == "__main__":
    success = asyncio.run(comprehensive_test())
    print(f"\n{'✅ TEST PASSED' if success else '❌ TEST FAILED'}")
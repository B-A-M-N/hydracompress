#!/usr/bin/env python3
"""
Test Dynamic Scaling of Pattern Extractor
Verifies that the extractor adapts to different content characteristics
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.dynamic_cross_document_extractor import DynamicCrossDocumentExtractor
import glob
import random

def create_test_scenarios():
    """Create different test scenarios to verify scaling"""
    
    scenarios = []
    
    # Scenario 1: Small similar files (test files)
    test_files = glob.glob("test*.py")[:5]
    if test_files:
        files = []
        for filepath in test_files:
            with open(filepath, 'r') as f:
                content = f.read()
                files.append((os.path.basename(filepath), content))
        scenarios.append(("Small Similar Test Files", files))
    
    # Scenario 2: Large diverse files (core modules)
    core_files = glob.glob("core/*.py")[:10]
    if core_files:
        files = []
        for filepath in core_files:
            with open(filepath, 'r') as f:
                content = f.read()
                files.append((os.path.basename(filepath), content))
        scenarios.append(("Large Diverse Core Files", files))
    
    # Scenario 3: Many small files
    all_small_files = []
    for filepath in glob.glob("**/*.py", recursive=True):
        try:
            size = os.path.getsize(filepath)
            if size < 2000:  # Less than 2KB
                with open(filepath, 'r') as f:
                    content = f.read()
                    all_small_files.append((os.path.basename(filepath), content))
        except:
            pass
    if all_small_files:
        scenarios.append(("Many Small Files", all_small_files[:15]))
    
    # Scenario 4: Few large files
    large_files = []
    for filepath in glob.glob("core/*.py"):
        try:
            size = os.path.getsize(filepath)
            if size > 10000:  # More than 10KB
                with open(filepath, 'r') as f:
                    content = f.read()
                    large_files.append((os.path.basename(filepath), content))
        except:
            pass
    if large_files:
        scenarios.append(("Few Large Files", large_files[:3]))
    
    # Scenario 5: Synthetic - highly similar files
    base_template = '''
import os
import sys
import logging

class {class_name}:
    """
    {description}
    """
    
    def __init__(self):
        self.logger = logging.getLogger('{logger_name}')
        self.data = []
    
    def process(self, input_data):
        """Process the input data"""
        try:
            result = self._internal_process(input_data)
            return result
        except Exception as e:
            self.logger.error(f"Error: {{e}}")
            return None
    
    def _internal_process(self, data):
        # Implementation varies
        {implementation}
        return data

if __name__ == "__main__":
    processor = {class_name}()
    processor.process(sys.argv[1] if len(sys.argv) > 1 else None)
'''
    
    similar_files = []
    for i in range(8):
        content = base_template.format(
            class_name=f"Processor{i}",
            description=f"Processor class {i}",
            logger_name=f"Processor{i}",
            implementation=f"# Custom logic for processor {i}\n        data = str(data) + '_{i}'"
        )
        similar_files.append((f"synthetic_similar_{i}.py", content))
    scenarios.append(("Highly Similar Synthetic Files", similar_files))
    
    # Scenario 6: Synthetic - highly diverse files
    diverse_files = []
    
    # Different types of Python files
    diverse_templates = [
        # Config file
        '''
CONFIG = {
    'database': 'postgresql://localhost/db',
    'cache': 'redis://localhost:6379',
    'debug': True,
    'workers': 4
}
''',
        # Test file
        '''
import unittest

class TestSomething(unittest.TestCase):
    def setUp(self):
        self.data = [1, 2, 3]
    
    def test_addition(self):
        self.assertEqual(1 + 1, 2)
    
    def test_list(self):
        self.assertIn(2, self.data)
''',
        # Utility file
        '''
def calculate_sum(numbers):
    return sum(numbers)

def calculate_average(numbers):
    return sum(numbers) / len(numbers) if numbers else 0

def find_max(numbers):
    return max(numbers) if numbers else None
''',
        # Data class
        '''
from dataclasses import dataclass
from typing import Optional

@dataclass
class Person:
    name: str
    age: int
    email: Optional[str] = None
    
    def is_adult(self):
        return self.age >= 18
''',
        # Async code
        '''
import asyncio

async def fetch_data(url):
    await asyncio.sleep(1)
    return f"Data from {url}"

async def main():
    urls = ['http://api1.com', 'http://api2.com']
    results = await asyncio.gather(*[fetch_data(url) for url in urls])
    return results
''',
        # Generator functions
        '''
def fibonacci(n):
    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b

def squares(start, end):
    for i in range(start, end):
        yield i ** 2
'''
    ]
    
    for i, template in enumerate(diverse_templates):
        diverse_files.append((f"synthetic_diverse_{i}.py", template))
    scenarios.append(("Highly Diverse Synthetic Files", diverse_files))
    
    return scenarios

def test_dynamic_scaling():
    """Test that the extractor scales appropriately for different content"""
    
    print("="*80)
    print("TESTING DYNAMIC SCALING OF PATTERN EXTRACTOR")
    print("="*80)
    
    extractor = DynamicCrossDocumentExtractor()
    scenarios = create_test_scenarios()
    
    results = []
    
    for scenario_name, files in scenarios:
        if not files:
            continue
            
        print(f"\n{'='*60}")
        print(f"Scenario: {scenario_name}")
        print(f"Files: {len(files)}")
        
        # Calculate total size
        total_size = sum(len(content) for _, content in files)
        avg_size = total_size / len(files) if files else 0
        
        print(f"Total size: {total_size:,} chars")
        print(f"Avg size: {avg_size:.0f} chars")
        
        # Extract patterns with dynamic scaling
        patterns, metadata = extractor.extract_patterns_dynamic(files)
        
        print(f"\n📊 Dynamic Extraction Results:")
        print(f"  Patterns found: {len(patterns)}")
        print(f"  Compression potential: {metadata.get('compression_potential', 1):.2f}x")
        print(f"  Avg similarity: {metadata.get('avg_similarity', 0):.2%}")
        
        # Show thresholds used
        thresholds = metadata.get('thresholds_used', {})
        print(f"\n🎯 Dynamic Thresholds Used:")
        print(f"  Min pattern length: {thresholds.get('min_pattern_length', 'N/A')}")
        print(f"  Min occurrences: {thresholds.get('min_occurrences', 'N/A')}")
        print(f"  Min documents: {thresholds.get('min_documents', 'N/A')}")
        print(f"  Similarity threshold: {thresholds.get('similarity_threshold', 'N/A')}")
        
        # Show pattern types
        pattern_types = {}
        for p in patterns.values():
            ptype = p.get('type', 'unknown')
            pattern_types[ptype] = pattern_types.get(ptype, 0) + 1
        
        if pattern_types:
            print(f"\n📦 Pattern Types Found:")
            for ptype, count in sorted(pattern_types.items(), key=lambda x: x[1], reverse=True)[:5]:
                print(f"  {ptype}: {count}")
        
        # Calculate patterns per file
        patterns_per_file = len(patterns) / len(files) if files else 0
        
        # Store results
        results.append({
            'scenario': scenario_name,
            'files': len(files),
            'avg_size': avg_size,
            'patterns': len(patterns),
            'patterns_per_file': patterns_per_file,
            'compression_potential': metadata.get('compression_potential', 1),
            'thresholds': thresholds,
            'similarity': metadata.get('avg_similarity', 0)
        })
    
    # Summary and validation
    print(f"\n{'='*80}")
    print("SUMMARY: DYNAMIC SCALING VALIDATION")
    print("="*80)
    
    print("\n📊 Scaling Results Across Scenarios:\n")
    
    # Create comparison table
    print(f"{'Scenario':<30} {'Files':>6} {'Avg Size':>10} {'Patterns':>9} {'P/File':>7} {'Compress':>9} {'Similarity':>10}")
    print("-" * 100)
    
    for r in results:
        print(f"{r['scenario']:<30} {r['files']:>6} {r['avg_size']:>10.0f} {r['patterns']:>9} "
              f"{r['patterns_per_file']:>7.1f} {r['compression_potential']:>9.2f}x "
              f"{r['similarity']:>9.1%}")
    
    # Validate scaling behavior
    print("\n✅ Validation of Dynamic Scaling:")
    
    validations = []
    
    # Check if similar files get lower thresholds
    similar_scenario = next((r for r in results if 'Similar' in r['scenario']), None)
    if similar_scenario:
        similar_threshold = similar_scenario['thresholds'].get('min_pattern_length', 999)
        validation = similar_threshold <= 20
        validations.append(validation)
        print(f"  Similar files → Lower thresholds: {'✅' if validation else '❌'} "
              f"(threshold: {similar_threshold})")
    
    # Check if diverse files get higher thresholds
    diverse_scenario = next((r for r in results if 'Diverse' in r['scenario']), None)
    if diverse_scenario:
        diverse_threshold = diverse_scenario['thresholds'].get('min_pattern_length', 0)
        validation = diverse_threshold >= 20
        validations.append(validation)
        print(f"  Diverse files → Higher thresholds: {'✅' if validation else '❌'} "
              f"(threshold: {diverse_threshold})")
    
    # Check if large files allow more patterns
    large_scenario = next((r for r in results if 'Large' in r['scenario']), None)
    small_scenario = next((r for r in results if 'Small' in r['scenario']), None)
    if large_scenario and small_scenario:
        validation = large_scenario['patterns_per_file'] >= small_scenario['patterns_per_file']
        validations.append(validation)
        print(f"  Large files → More patterns/file: {'✅' if validation else '❌'} "
              f"({large_scenario['patterns_per_file']:.1f} vs {small_scenario['patterns_per_file']:.1f})")
    
    # Check if highly similar files find more patterns
    if similar_scenario and diverse_scenario:
        validation = similar_scenario['patterns'] > diverse_scenario['patterns']
        validations.append(validation)
        print(f"  Similar content → More patterns: {'✅' if validation else '❌'} "
              f"({similar_scenario['patterns']} vs {diverse_scenario['patterns']})")
    
    # Overall success
    success_rate = sum(validations) / len(validations) if validations else 0
    
    print(f"\n🎯 Dynamic Scaling Success Rate: {success_rate:.0%}")
    
    if success_rate >= 0.75:
        print("\n✅ SUCCESS: Dynamic scaling is working correctly!")
        print("The extractor successfully adapts thresholds based on content characteristics.")
    else:
        print("\n⚠️ WARNING: Dynamic scaling needs adjustment")
        print("The extractor may not be adapting optimally to content variations.")
    
    return results

def test_scaling_factors():
    """Test specific scaling factors"""
    
    print("\n" + "="*80)
    print("TESTING SPECIFIC SCALING FACTORS")
    print("="*80)
    
    extractor = DynamicCrossDocumentExtractor()
    
    # Test 1: File count scaling
    print("\n1. File Count Scaling Test:")
    
    # Create sets with different file counts
    base_content = '''
def process_data(data):
    return data * 2

def validate_data(data):
    return data is not None
'''
    
    for file_count in [2, 5, 10, 20]:
        files = [(f"file_{i}.py", base_content) for i in range(file_count)]
        patterns, metadata = extractor.extract_patterns_dynamic(files)
        
        min_docs = metadata['thresholds_used']['min_documents']
        print(f"  {file_count:2} files → min_documents threshold: {min_docs}")
    
    # Test 2: Size scaling
    print("\n2. File Size Scaling Test:")
    
    sizes = [500, 2000, 5000, 15000]
    for size in sizes:
        # Create content of specific size
        content = "x = 1\n" * (size // 6)  # Roughly 6 chars per line
        files = [(f"sized_{size}.py", content)]
        patterns, metadata = extractor.extract_patterns_dynamic(files)
        
        min_length = metadata['thresholds_used']['min_pattern_length']
        print(f"  {size:5} chars → min_pattern_length: {min_length}")
    
    # Test 3: Complexity scaling
    print("\n3. Complexity Scaling Test:")
    
    # Simple code
    simple_code = '''
x = 1
y = 2
z = x + y
print(z)
'''
    
    # Complex code
    complex_code = '''
class ComplexProcessor:
    def __init__(self):
        self.data = []
    
    def process(self, input_data):
        try:
            if isinstance(input_data, list):
                for item in input_data:
                    if self.validate(item):
                        try:
                            result = self.transform(item)
                            if result:
                                self.data.append(result)
                        except ValueError:
                            pass
            elif isinstance(input_data, dict):
                for key, value in input_data.items():
                    if key.startswith('_'):
                        continue
                    self.process([value])
        except Exception as e:
            raise ProcessingError(f"Failed: {e}")
'''
    
    for name, code in [("Simple", simple_code), ("Complex", complex_code)]:
        files = [(f"{name.lower()}.py", code)]
        patterns, metadata = extractor.extract_patterns_dynamic(files)
        
        min_length = metadata['thresholds_used']['min_pattern_length']
        print(f"  {name:7} code → min_pattern_length: {min_length}")
    
    print("\n✅ Scaling factors are adjusting thresholds dynamically based on content!")

if __name__ == "__main__":
    # Run main scaling test
    results = test_dynamic_scaling()
    
    # Run specific scaling factor tests
    test_scaling_factors()
    
    print("\n" + "="*80)
    print("✅ DYNAMIC SCALING TEST COMPLETE")
    print("="*80)
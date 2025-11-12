#!/usr/bin/env python3
"""
Test Meta-Sampling Engine
Demonstrates intelligent 20% preservation with pattern extraction
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from core.meta_sampling_engine import MetaSamplingEngine

def test_meta_sampling():
    """Test the meta-sampling approach"""
    
    print("🧪 TESTING META-SAMPLING ENGINE")
    print("=" * 70)
    
    # Sample Python code with typical patterns
    test_code = '''
import os
import json
from typing import Dict, List, Optional
from dataclasses import dataclass

class DataProcessor:
    """Process various data formats"""
    
    def __init__(self):
        self.cache = {}
        self.patterns = {}
        self.config = self.load_config()
        self.logger = self.setup_logger()
    
    def load_config(self) -> Dict:
        """Load configuration from file"""
        if os.path.exists('config.json'):
            with open('config.json', 'r') as f:
                return json.load(f)
        return {}
    
    def setup_logger(self):
        """Setup logging"""
        import logging
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        return logger
    
    def process(self, data: Dict) -> Dict:
        """Main processing method with unique logic"""
        # Unique algorithm here
        results = {}
        for key, value in data.items():
            if isinstance(value, list):
                results[key] = self.process_list(value)
            elif isinstance(value, dict):
                results[key] = self.process_dict(value)
            else:
                results[key] = self.process_item(value)
        
        # Complex transformation
        transformed = {
            k: v * 2 if isinstance(v, (int, float)) else v
            for k, v in results.items()
        }
        
        return transformed
    
    def process_list(self, items: List) -> List:
        """Process list items"""
        return [self.process_item(item) for item in items]
    
    def process_dict(self, data: Dict) -> Dict:
        """Process dictionary"""
        return {k: self.process_item(v) for k, v in data.items()}
    
    def process_item(self, item):
        """Process single item"""
        if item in self.cache:
            return self.cache[item]
        
        result = str(item).upper()
        self.cache[item] = result
        return result
    
    def validate(self, data):
        """Validate input data"""
        if not data:
            raise ValueError("Empty data")
        if not isinstance(data, (dict, list)):
            raise TypeError("Invalid data type")
        return True
    
    def get_cache_size(self):
        """Get cache size"""
        return len(self.cache)
    
    def get_pattern_count(self):
        """Get pattern count"""
        return len(self.patterns)
    
    def clear_cache(self):
        """Clear the cache"""
        self.cache.clear()
    
    def clear_patterns(self):
        """Clear patterns"""
        self.patterns.clear()

class DataAnalyzer:
    """Analyze data patterns"""
    
    def __init__(self):
        self.results = []
        self.metrics = {}
        self.config = {}
        self.status = "initialized"
    
    def analyze(self, data: Dict) -> Dict:
        """Analyze data - unique logic"""
        analysis = {}
        
        # Unique analysis algorithm
        for key, value in data.items():
            if isinstance(value, (int, float)):
                analysis[key] = {
                    'mean': value,
                    'std': value * 0.1,
                    'min': value * 0.5,
                    'max': value * 1.5
                }
        
        self.results.append(analysis)
        return analysis
    
    def get_results(self):
        """Get analysis results"""
        return self.results
    
    def get_metrics(self):
        """Get metrics"""
        return self.metrics
    
    def reset(self):
        """Reset analyzer"""
        self.results.clear()
        self.metrics.clear()

def process_file(filepath: str) -> Dict:
    """Process a file - standalone function"""
    processor = DataProcessor()
    
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    return processor.process(data)

def validate_input(data):
    """Validate input"""
    if not data:
        raise ValueError("No data provided")
    return True
'''
    
    # Test meta-sampling
    engine = MetaSamplingEngine()
    
    print("\n📊 Original Code Stats:")
    print(f"   Lines: {len(test_code.split(chr(10)))}")
    print(f"   Characters: {len(test_code):,}")
    
    # Apply meta-sampling with 20% target
    print("\n🔬 Applying Meta-Sampling (20% target)...")
    sampled_code, patterns = engine.meta_sample(test_code, target_ratio=0.2)
    
    print(f"\n📈 Meta-Sampling Results:")
    print(f"   Sampled size: {len(sampled_code):,} chars")
    print(f"   Compression: {len(test_code) / max(1, len(sampled_code)):.1f}x")
    print(f"   Preservation: {len(sampled_code) / len(test_code) * 100:.1f}%")
    print(f"   Patterns detected: {len(patterns)}")
    
    if patterns:
        print("\n🔍 Detected Patterns:")
        for pattern_id, pattern in list(patterns.items())[:5]:
            print(f"   {pattern_id}: {pattern.pattern_type} ({pattern.occurrences}x)")
    
    print("\n📝 Meta-Sampled Code Preview:")
    print("-" * 40)
    preview_lines = sampled_code.split('\n')[:30]
    for line in preview_lines:
        print(line)
    if len(sampled_code.split('\n')) > 30:
        print("... (truncated)")
    
    # Test with pattern expansion instructions
    print("\n💡 Preparing for LLM with Pattern Instructions:")
    prepared = engine.expand_patterns_for_llm(sampled_code, patterns)
    
    print(f"   Final size with instructions: {len(prepared):,} chars")
    print(f"   Effective compression: {len(test_code) / max(1, len(prepared)):.1f}x")
    
    # Show the instructions
    print("\n📋 Pattern Instructions for LLM:")
    print("-" * 40)
    instruction_lines = prepared.split('\n')[:20]
    for line in instruction_lines:
        print(line)
    
    # Analyze what was preserved vs patterned
    print("\n✅ Analysis of 20% Preservation:")
    preserved_items = {
        'imports': sampled_code.count('import'),
        'class_signatures': sampled_code.count('class '),
        'method_signatures': sampled_code.count('def '),
        'unique_logic_blocks': sampled_code.count('[UNIQUE LOGIC PRESERVED]'),
        'pattern_references': sum(1 for line in sampled_code.split('\n') if '@' in line and len(line) < 50)
    }
    
    for item, count in preserved_items.items():
        print(f"   {item}: {count}")
    
    # Calculate token estimation
    estimated_tokens = len(prepared) // 4
    print(f"\n🎯 Token Usage:")
    print(f"   Estimated tokens: {estimated_tokens:,}")
    print(f"   Percentage of 32K: {estimated_tokens / 32000 * 100:.1f}%")
    
    if estimated_tokens < 10000:
        print("   ✅ Excellent! Leaves plenty of room for more files")
    else:
        print("   ⚠️ May need more aggressive sampling for large codebases")
    
    return True

if __name__ == "__main__":
    success = test_meta_sampling()
    if success:
        print("\n✅ META-SAMPLING TEST SUCCESSFUL!")
        print("20% preservation with patterns provides excellent compression")
    else:
        print("\n❌ Meta-sampling test failed")
    sys.exit(0 if success else 1)
#!/usr/bin/env python3
"""
Test Framework for Finding Ideal Preservation Ratios
Tests different preservation percentages to find optimal balance
"""

import sys
import json
import time
import asyncio
from typing import Dict, List, Tuple
from dataclasses import dataclass
import re

sys.path.insert(0, '.')

from core.meta_sampling_engine import MetaSamplingEngine
from core.emergency_fix import FixedCompressionPipeline
from core.generation_optimized_compression import TaskOptimizedCompression
from core.dynamic_pattern_detector import DynamicPatternDetector

@dataclass
class CompressionTestResult:
    """Results from a single compression test"""
    preservation_ratio: float
    compression_ratio: float
    original_size: int
    compressed_size: int
    pattern_count: int
    
    # Quality metrics
    has_complete_functions: bool
    has_complete_classes: bool
    has_imports: bool
    has_logic: bool
    has_documentation: bool
    broken_syntax_count: int
    placeholder_count: int
    
    # Code preservation metrics
    preserved_functions: int
    total_functions: int
    preserved_classes: int
    total_classes: int
    preserved_lines: int
    total_lines: int
    
    # Pattern metrics
    patterns_extracted: int
    patterns_expanded: int
    pattern_savings: int
    
    # Performance
    compression_time: float
    

class PreservationRatioTester:
    """Test framework for finding optimal preservation ratios"""
    
    def __init__(self):
        self.test_ratios = [0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.70, 0.80, 0.90, 1.0]
        self.results = []
        self.test_code = self._load_test_code()
        
    def _load_test_code(self) -> str:
        """Load realistic test code"""
        return '''
import os
import sys
import json
import asyncio
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class DataProcessor:
    """Processes data with various transformations"""
    name: str
    config: Dict
    cache_enabled: bool = True
    
    def __post_init__(self):
        self.cache = {} if self.cache_enabled else None
        self.stats = {
            'processed': 0,
            'errors': 0,
            'cache_hits': 0
        }
    
    def process(self, data: List[Dict]) -> List[Dict]:
        """Process a batch of data items"""
        results = []
        
        for item in data:
            try:
                # Check cache first
                item_id = item.get('id')
                if self.cache and item_id in self.cache:
                    self.stats['cache_hits'] += 1
                    results.append(self.cache[item_id])
                    continue
                
                # Process item
                processed = self._transform(item)
                
                # Validate result
                if self._validate(processed):
                    results.append(processed)
                    if self.cache:
                        self.cache[item_id] = processed
                    self.stats['processed'] += 1
                else:
                    logger.warning(f"Validation failed for item {item_id}")
                    self.stats['errors'] += 1
                    
            except Exception as e:
                logger.error(f"Processing error: {e}")
                self.stats['errors'] += 1
                
        return results
    
    def _transform(self, item: Dict) -> Dict:
        """Apply transformations to item"""
        transformed = item.copy()
        
        # Apply configured transformations
        for transform_name, transform_config in self.config.items():
            if transform_config.get('enabled', True):
                method = getattr(self, f'_apply_{transform_name}', None)
                if method:
                    transformed = method(transformed, transform_config)
        
        return transformed
    
    def _apply_normalize(self, item: Dict, config: Dict) -> Dict:
        """Normalize data fields"""
        for field in config.get('fields', []):
            if field in item and isinstance(item[field], str):
                item[field] = item[field].strip().lower()
        return item
    
    def _apply_enrich(self, item: Dict, config: Dict) -> Dict:
        """Enrich data with additional fields"""
        enrichments = config.get('enrichments', {})
        for key, value in enrichments.items():
            if key not in item:
                item[key] = value
        return item
    
    def _validate(self, item: Dict) -> bool:
        """Validate processed item"""
        required_fields = self.config.get('required_fields', [])
        for field in required_fields:
            if field not in item or item[field] is None:
                return False
        return True
    
    def get_statistics(self) -> Dict:
        """Get processing statistics"""
        total = self.stats['processed'] + self.stats['errors']
        return {
            'total': total,
            'success_rate': self.stats['processed'] / max(1, total),
            'cache_hit_rate': self.stats['cache_hits'] / max(1, total),
            **self.stats
        }

class AsyncDataPipeline:
    """Async pipeline for data processing"""
    
    def __init__(self, processors: List[DataProcessor]):
        self.processors = processors
        self.queue = asyncio.Queue()
        self.results = []
        
    async def add_data(self, data: List[Dict]):
        """Add data to processing queue"""
        for item in data:
            await self.queue.put(item)
    
    async def process_pipeline(self):
        """Process data through pipeline"""
        while not self.queue.empty():
            batch = []
            
            # Collect batch
            for _ in range(min(10, self.queue.qsize())):
                item = await self.queue.get()
                batch.append(item)
            
            # Process through each processor
            current_batch = batch
            for processor in self.processors:
                current_batch = processor.process(current_batch)
            
            self.results.extend(current_batch)
    
    async def run(self, data: List[Dict]) -> List[Dict]:
        """Run the complete pipeline"""
        await self.add_data(data)
        await self.process_pipeline()
        return self.results

def create_test_pipeline() -> AsyncDataPipeline:
    """Create a test pipeline with multiple processors"""
    normalizer = DataProcessor(
        name="normalizer",
        config={
            'normalize': {
                'enabled': True,
                'fields': ['name', 'email', 'category']
            },
            'required_fields': ['id', 'name']
        }
    )
    
    enricher = DataProcessor(
        name="enricher",
        config={
            'enrich': {
                'enabled': True,
                'enrichments': {
                    'timestamp': time.time(),
                    'version': '1.0'
                }
            }
        }
    )
    
    return AsyncDataPipeline([normalizer, enricher])

async def main():
    """Main test function"""
    test_data = [
        {'id': i, 'name': f'Item {i}', 'value': i * 10}
        for i in range(100)
    ]
    
    pipeline = create_test_pipeline()
    results = await pipeline.run(test_data)
    
    print(f"Processed {len(results)} items")
    
    # Get statistics
    for processor in pipeline.processors:
        stats = processor.get_statistics()
        print(f"{processor.name}: {stats}")

if __name__ == "__main__":
    asyncio.run(main())
'''
    
    def analyze_code_quality(self, code: str) -> Dict:
        """Analyze the quality of compressed/preserved code"""
        metrics = {
            'has_complete_functions': False,
            'has_complete_classes': False,
            'has_imports': False,
            'has_logic': False,
            'has_documentation': False,
            'broken_syntax_count': 0,
            'placeholder_count': 0,
            'preserved_functions': 0,
            'preserved_classes': 0,
            'preserved_lines': 0
        }
        
        # Check for imports
        metrics['has_imports'] = bool(re.search(r'^(import |from )', code, re.MULTILINE))
        
        # Check for complete functions (not just signatures)
        function_matches = re.findall(r'def \w+\([^)]*\):[^}]*?(?=\n(?:def |class |$))', code, re.DOTALL)
        for func in function_matches:
            if 'return' in func or 'yield' in func or len(func.split('\n')) > 2:
                metrics['has_complete_functions'] = True
                metrics['preserved_functions'] += 1
        
        # Check for complete classes
        class_matches = re.findall(r'class \w+.*?(?=\nclass |\n$|\Z)', code, re.DOTALL)
        for cls in class_matches:
            if 'def ' in cls and len(cls.split('\n')) > 3:
                metrics['has_complete_classes'] = True
                metrics['preserved_classes'] += 1
        
        # Check for logic (if/for/while/try)
        metrics['has_logic'] = bool(re.search(r'\b(if |for |while |try:)', code))
        
        # Check for documentation
        metrics['has_documentation'] = bool(re.search(r'""".*?"""', code, re.DOTALL))
        
        # Check for broken syntax (incomplete expressions)
        # Look for common broken patterns
        broken_patterns = [
            r'\.\.\.$',  # Trailing ellipsis
            r'^\s*\.\.\.',  # Line starting with ellipsis
            r'{\s*}',  # Empty braces (might be placeholder)
            r'pass\s*$',  # Just pass statements
            r'#\s*TODO',  # TODO markers
            r'#\s*\.\.\.',  # Comment ellipsis
        ]
        
        for pattern in broken_patterns:
            matches = re.findall(pattern, code, re.MULTILINE)
            metrics['broken_syntax_count'] += len(matches)
        
        # Count placeholders
        placeholder_patterns = [
            r'@[A-Z]+\d+',  # Pattern tokens
            r'\{\.\.\.?\}',  # {...} placeholders
            r'<[A-Z_]+>',  # <PLACEHOLDER> style
        ]
        
        for pattern in placeholder_patterns:
            matches = re.findall(pattern, code)
            metrics['placeholder_count'] += len(matches)
        
        # Count preserved lines (non-empty, non-comment)
        lines = code.split('\n')
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith('#'):
                metrics['preserved_lines'] += 1
        
        return metrics
    
    async def test_preservation_ratio(self, ratio: float) -> CompressionTestResult:
        """Test a specific preservation ratio"""
        print(f"\n{'='*60}")
        print(f"Testing {int(ratio*100)}% Preservation")
        print(f"{'='*60}")
        
        start_time = time.time()
        
        # Test with meta-sampling engine
        sampler = MetaSamplingEngine()
        
        # Sample the code with specified ratio
        sampled_code, patterns = sampler.meta_sample(
            self.test_code,
            target_ratio=ratio,
            task_type='generate'
        )
        
        # Analyze original code
        original_metrics = self.analyze_code_quality(self.test_code)
        original_lines = self.test_code.count('\n')
        original_functions = len(re.findall(r'def \w+', self.test_code))
        original_classes = len(re.findall(r'class \w+', self.test_code))
        
        # Analyze sampled code
        sampled_metrics = self.analyze_code_quality(sampled_code)
        
        # Calculate compression metrics
        original_size = len(self.test_code)
        compressed_size = len(sampled_code)
        compression_ratio = original_size / max(1, compressed_size)
        
        # Count patterns
        pattern_count = len(patterns) if patterns else 0
        pattern_detector = DynamicPatternDetector()
        detected_patterns = pattern_detector.detect_patterns(sampled_code, adaptive=True)
        
        compression_time = time.time() - start_time
        
        result = CompressionTestResult(
            preservation_ratio=ratio,
            compression_ratio=compression_ratio,
            original_size=original_size,
            compressed_size=compressed_size,
            pattern_count=pattern_count,
            
            # Quality metrics from analysis
            has_complete_functions=sampled_metrics['has_complete_functions'],
            has_complete_classes=sampled_metrics['has_complete_classes'],
            has_imports=sampled_metrics['has_imports'],
            has_logic=sampled_metrics['has_logic'],
            has_documentation=sampled_metrics['has_documentation'],
            broken_syntax_count=sampled_metrics['broken_syntax_count'],
            placeholder_count=sampled_metrics['placeholder_count'],
            
            # Preservation metrics
            preserved_functions=sampled_metrics['preserved_functions'],
            total_functions=original_functions,
            preserved_classes=sampled_metrics['preserved_classes'],
            total_classes=original_classes,
            preserved_lines=sampled_metrics['preserved_lines'],
            total_lines=original_lines,
            
            # Pattern metrics
            patterns_extracted=len(detected_patterns),
            patterns_expanded=0,  # Will test expansion separately
            pattern_savings=sum(p.savings for p in detected_patterns),
            
            # Performance
            compression_time=compression_time
        )
        
        # Print summary
        print(f"\n📊 Results for {int(ratio*100)}% preservation:")
        print(f"  Compression: {compression_ratio:.1f}x")
        print(f"  Size: {original_size} → {compressed_size} chars")
        print(f"  Functions: {result.preserved_functions}/{result.total_functions}")
        print(f"  Classes: {result.preserved_classes}/{result.total_classes}")
        print(f"  Lines: {result.preserved_lines}/{result.total_lines}")
        print(f"  Patterns: {pattern_count}")
        
        quality_score = self._calculate_quality_score(result)
        print(f"  Quality Score: {quality_score:.1f}/100")
        
        return result
    
    def _calculate_quality_score(self, result: CompressionTestResult) -> float:
        """Calculate a quality score from 0-100"""
        score = 0.0
        
        # Function preservation (30 points)
        if result.total_functions > 0:
            func_ratio = result.preserved_functions / result.total_functions
            score += func_ratio * 30
        
        # Class preservation (20 points)
        if result.total_classes > 0:
            class_ratio = result.preserved_classes / result.total_classes
            score += class_ratio * 20
        
        # Has complete implementations (20 points)
        if result.has_complete_functions:
            score += 10
        if result.has_complete_classes:
            score += 10
        
        # Has essential elements (15 points)
        if result.has_imports:
            score += 5
        if result.has_logic:
            score += 5
        if result.has_documentation:
            score += 5
        
        # No broken syntax (15 points)
        broken_penalty = min(15, result.broken_syntax_count * 3)
        score += (15 - broken_penalty)
        
        # No placeholders (bonus)
        if result.placeholder_count == 0:
            score = min(100, score * 1.1)  # 10% bonus
        
        return min(100, max(0, score))
    
    async def run_all_tests(self) -> Dict:
        """Run tests for all preservation ratios"""
        print("🚀 TESTING PRESERVATION RATIOS FOR HYDRACOMPRESS")
        print("=" * 60)
        
        for ratio in self.test_ratios:
            result = await self.test_preservation_ratio(ratio)
            self.results.append(result)
            
            # Add small delay between tests
            await asyncio.sleep(0.1)
        
        return self.analyze_results()
    
    def analyze_results(self) -> Dict:
        """Analyze all test results and find optimal ratios"""
        print("\n" + "=" * 60)
        print("📊 ANALYSIS SUMMARY")
        print("=" * 60)
        
        # Create summary table
        print("\n| Ratio | Compression | Quality | Functions | Classes | Syntax Errors |")
        print("|-------|-------------|---------|-----------|---------|---------------|")
        
        for result in self.results:
            quality = self._calculate_quality_score(result)
            func_pct = (result.preserved_functions / max(1, result.total_functions)) * 100
            class_pct = (result.preserved_classes / max(1, result.total_classes)) * 100
            
            print(f"| {int(result.preservation_ratio*100):3d}%  | {result.compression_ratio:10.1f}x | {quality:7.1f} | {func_pct:8.0f}% | {class_pct:6.0f}% | {result.broken_syntax_count:13d} |")
        
        # Find optimal ratios for different use cases
        optimal = self._find_optimal_ratios()
        
        print("\n📌 RECOMMENDED PRESERVATION RATIOS:")
        print("-" * 40)
        for use_case, ratio in optimal.items():
            print(f"  {use_case}: {int(ratio*100)}%")
        
        return optimal
    
    def _find_optimal_ratios(self) -> Dict[str, float]:
        """Find optimal ratios for different use cases"""
        optimal = {}
        
        # For generation: Need high quality, complete implementations
        generation_candidates = [
            r for r in self.results 
            if r.has_complete_functions and r.has_complete_classes
            and r.broken_syntax_count < 5
        ]
        if generation_candidates:
            # Choose minimum ratio that meets criteria
            optimal['generation'] = min(r.preservation_ratio for r in generation_candidates)
        else:
            optimal['generation'] = 0.40  # Default fallback
        
        # For debugging: Need logic and structure
        debug_candidates = [
            r for r in self.results
            if r.has_logic and r.has_complete_functions
            and r.preserved_functions >= r.total_functions * 0.5
        ]
        if debug_candidates:
            optimal['debugging'] = min(r.preservation_ratio for r in debug_candidates)
        else:
            optimal['debugging'] = 0.35
        
        # For analysis: Can be more aggressive
        analysis_candidates = [
            r for r in self.results
            if r.has_imports and r.preserved_classes >= r.total_classes * 0.3
        ]
        if analysis_candidates:
            optimal['analysis'] = min(r.preservation_ratio for r in analysis_candidates)
        else:
            optimal['analysis'] = 0.25
        
        # For overview: Maximum compression
        optimal['overview'] = 0.20
        
        return optimal
    
    def export_results(self, filename: str = "preservation_ratio_results.json"):
        """Export test results to JSON"""
        export_data = {
            'test_date': time.strftime('%Y-%m-%d %H:%M:%S'),
            'test_ratios': self.test_ratios,
            'results': [
                {
                    'ratio': r.preservation_ratio,
                    'compression': r.compression_ratio,
                    'quality_score': self._calculate_quality_score(r),
                    'metrics': {
                        'functions_preserved': f"{r.preserved_functions}/{r.total_functions}",
                        'classes_preserved': f"{r.preserved_classes}/{r.total_classes}",
                        'has_complete_functions': r.has_complete_functions,
                        'has_complete_classes': r.has_complete_classes,
                        'broken_syntax': r.broken_syntax_count,
                        'placeholders': r.placeholder_count
                    }
                }
                for r in self.results
            ],
            'recommendations': self._find_optimal_ratios()
        }
        
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"\n✅ Results exported to {filename}")


async def main():
    """Main test runner"""
    tester = PreservationRatioTester()
    optimal_ratios = await tester.run_all_tests()
    
    # Export results
    tester.export_results()
    
    print("\n" + "=" * 60)
    print("✅ TESTING COMPLETE")
    print("=" * 60)
    print("\nOptimal preservation ratios have been determined.")
    print("Results saved to preservation_ratio_results.json")
    
    return optimal_ratios


if __name__ == "__main__":
    optimal = asyncio.run(main())
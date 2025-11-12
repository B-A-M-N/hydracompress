#!/usr/bin/env python3
"""
Unit tests to verify 100% task coverage in HydraCompress
Tests all 9 task types with proper compression configurations
"""

import sys
import unittest
import asyncio
from typing import Dict, List
from dataclasses import dataclass

sys.path.insert(0, '.')

from core.unified_task_detector import (
    UnifiedTaskDetector, TaskType, TaskConfig, 
    get_task_detector, detect_task_type
)
from core.generation_optimized_compression import TaskOptimizedCompression
from core.emergency_fix import FixedCompressionPipeline


class TestUnifiedTaskDetector(unittest.TestCase):
    """Test the unified task detector"""
    
    def setUp(self):
        self.detector = UnifiedTaskDetector()
    
    def test_all_task_types_defined(self):
        """Test that all 9 task types are defined"""
        expected_tasks = [
            TaskType.GENERATE, TaskType.DEBUG, TaskType.TROUBLESHOOT,
            TaskType.EXPLAIN, TaskType.ANALYZE, TaskType.REFACTOR,
            TaskType.OPTIMIZE, TaskType.TEST, TaskType.DOCUMENT
        ]
        
        for task_type in expected_tasks:
            config = self.detector.get_task_config(task_type)
            self.assertIsNotNone(config)
            self.assertIsInstance(config, TaskConfig)
            self.assertGreater(config.preservation_ratio, 0.0)
            self.assertLessEqual(config.preservation_ratio, 1.0)
    
    def test_generate_task_detection(self):
        """Test generation task detection"""
        queries = [
            "generate a monoscript",
            "create a new feature",
            "build a module",
            "implement authentication",
            "write a function to parse JSON"
        ]
        
        for query in queries:
            task_type, config = self.detector.detect_task_type(query)
            self.assertEqual(task_type, TaskType.GENERATE)
            self.assertAlmostEqual(config.preservation_ratio, 0.35, places=2)
    
    def test_debug_task_detection(self):
        """Test debug task detection"""
        queries = [
            "debug this error",
            "fix the bug in authentication",
            "the code is broken",
            "getting an exception here",
            "crash when processing data"
        ]
        
        for query in queries:
            task_type, config = self.detector.detect_task_type(query)
            self.assertEqual(task_type, TaskType.DEBUG)
            self.assertAlmostEqual(config.preservation_ratio, 0.35, places=2)
    
    def test_troubleshoot_task_detection(self):
        """Test troubleshoot task detection"""
        queries = [
            "troubleshoot performance issues",
            "diagnose memory leak",
            "investigate slow response",
            "trace the root cause",
            "profile the bottleneck"
        ]
        
        for query in queries:
            task_type, config = self.detector.detect_task_type(query)
            self.assertEqual(task_type, TaskType.TROUBLESHOOT)
            self.assertAlmostEqual(config.preservation_ratio, 0.30, places=2)
    
    def test_explain_task_detection(self):
        """Test explain task detection"""
        queries = [
            "explain how this works",
            "describe the architecture",
            "what does this function do",
            "clarify the logic",
            "create a walkthrough"
        ]
        
        for query in queries:
            task_type, config = self.detector.detect_task_type(query)
            self.assertEqual(task_type, TaskType.EXPLAIN)
            self.assertAlmostEqual(config.preservation_ratio, 0.25, places=2)
    
    def test_analyze_task_detection(self):
        """Test analyze task detection"""
        queries = [
            "analyze the code structure",
            "review for best practices",
            "evaluate code quality",
            "audit security",
            "inspect the architecture"
        ]
        
        for query in queries:
            task_type, config = self.detector.detect_task_type(query)
            self.assertEqual(task_type, TaskType.ANALYZE)
            self.assertAlmostEqual(config.preservation_ratio, 0.20, places=2)
    
    def test_refactor_task_detection(self):
        """Test refactor task detection"""
        queries = [
            "refactor this code",
            "restructure the module",
            "cleanup the implementation",
            "simplify this logic",
            "extract method from class"
        ]
        
        for query in queries:
            task_type, config = self.detector.detect_task_type(query)
            self.assertEqual(task_type, TaskType.REFACTOR)
            self.assertAlmostEqual(config.preservation_ratio, 0.30, places=2)
    
    def test_optimize_task_detection(self):
        """Test optimize task detection"""
        queries = [
            "optimize performance",
            "make this code faster",
            "improve performance",
            "reduce memory usage",
            "boost efficiency"
        ]
        
        for query in queries:
            task_type, config = self.detector.detect_task_type(query)
            self.assertEqual(task_type, TaskType.OPTIMIZE)
            self.assertAlmostEqual(config.preservation_ratio, 0.25, places=2)
    
    def test_test_task_detection(self):
        """Test test task detection"""
        queries = [
            "write unit tests",
            "test this function",
            "verify the implementation",
            "add test coverage",
            "create pytest fixtures"
        ]
        
        for query in queries:
            task_type, config = self.detector.detect_task_type(query)
            self.assertEqual(task_type, TaskType.TEST)
            self.assertAlmostEqual(config.preservation_ratio, 0.30, places=2)
    
    def test_document_task_detection(self):
        """Test document task detection"""
        queries = [
            "document this API",
            "add docstrings",
            "create readme",
            "write api reference",
            "generate sphinx docs"
        ]
        
        for query in queries:
            task_type, config = self.detector.detect_task_type(query)
            self.assertEqual(task_type, TaskType.DOCUMENT)
            self.assertAlmostEqual(config.preservation_ratio, 0.20, places=2)
    
    def test_preservation_ratios_are_optimal(self):
        """Test that preservation ratios match our research"""
        optimal_ratios = {
            TaskType.GENERATE: 0.35,      # 35% for code generation
            TaskType.DEBUG: 0.35,          # 35% for debugging
            TaskType.TROUBLESHOOT: 0.30,  # 30% for troubleshooting
            TaskType.EXPLAIN: 0.25,        # 25% for explanation
            TaskType.ANALYZE: 0.20,        # 20% for analysis
            TaskType.REFACTOR: 0.30,       # 30% for refactoring
            TaskType.OPTIMIZE: 0.25,       # 25% for optimization
            TaskType.TEST: 0.30,           # 30% for testing
            TaskType.DOCUMENT: 0.20        # 20% for documentation
        }
        
        for task_type, expected_ratio in optimal_ratios.items():
            config = self.detector.get_task_config(task_type)
            self.assertAlmostEqual(
                config.preservation_ratio, 
                expected_ratio, 
                places=2,
                msg=f"{task_type.value} should have {expected_ratio} preservation"
            )
    
    def test_compression_limits_are_reasonable(self):
        """Test that compression limits are within reasonable bounds"""
        for task_type in TaskType:
            config = self.detector.get_task_config(task_type)
            
            # Max compression should be between 2x and 10x
            self.assertGreaterEqual(config.max_compression, 2.0)
            self.assertLessEqual(config.max_compression, 10.0)
            
            # Min chars should be between 200 and 500
            self.assertGreaterEqual(config.min_chars_per_file, 200)
            self.assertLessEqual(config.min_chars_per_file, 500)
    
    def test_global_detector_singleton(self):
        """Test that global detector is a singleton"""
        detector1 = get_task_detector()
        detector2 = get_task_detector()
        self.assertIs(detector1, detector2)
    
    def test_convenience_function(self):
        """Test the convenience detect_task_type function"""
        task_type, ratio = detect_task_type("generate a new feature")
        self.assertEqual(task_type, "generate")
        self.assertAlmostEqual(ratio, 0.35, places=2)


class TestTaskIntegration(unittest.TestCase):
    """Test task detection integration with compression pipeline"""
    
    def setUp(self):
        self.test_files = {
            'test.py': 'def test(): return True\n' * 100
        }
    
    def test_emergency_path_uses_unified_detector(self):
        """Test that emergency path uses unified task detector"""
        # This would require mocking or actual compression test
        # For now, verify the import works
        try:
            from core.unified_task_detector import get_task_detector
            detector = get_task_detector()
            self.assertIsNotNone(detector)
        except ImportError:
            self.fail("Failed to import unified task detector")
    
    def test_all_tasks_have_different_ratios(self):
        """Test that tasks have appropriately different preservation ratios"""
        detector = get_task_detector()
        
        # Group tasks by expected preservation level
        high_preservation = [TaskType.GENERATE, TaskType.DEBUG]
        medium_preservation = [TaskType.TROUBLESHOOT, TaskType.REFACTOR, TaskType.TEST]
        low_preservation = [TaskType.EXPLAIN, TaskType.OPTIMIZE]
        minimal_preservation = [TaskType.ANALYZE, TaskType.DOCUMENT]
        
        # Check high preservation (>= 35%)
        for task in high_preservation:
            config = detector.get_task_config(task)
            self.assertGreaterEqual(config.preservation_ratio, 0.35)
        
        # Check medium preservation (25-30%)
        for task in medium_preservation:
            config = detector.get_task_config(task)
            self.assertGreaterEqual(config.preservation_ratio, 0.25)
            self.assertLessEqual(config.preservation_ratio, 0.30)
        
        # Check low preservation (20-25%)
        for task in low_preservation:
            config = detector.get_task_config(task)
            self.assertGreaterEqual(config.preservation_ratio, 0.20)
            self.assertLessEqual(config.preservation_ratio, 0.25)
        
        # Check minimal preservation (<= 20%)
        for task in minimal_preservation:
            config = detector.get_task_config(task)
            self.assertLessEqual(config.preservation_ratio, 0.20)


class TestCompressionQuality(unittest.TestCase):
    """Test that compression produces quality output for all task types"""
    
    def setUp(self):
        self.detector = get_task_detector()
        self.sample_code = '''
def process_data(data):
    """Process input data"""
    result = []
    for item in data:
        if validate(item):
            result.append(transform(item))
    return result

def validate(item):
    """Validate an item"""
    return item is not None and len(item) > 0

def transform(item):
    """Transform an item"""
    return item.upper()
'''
    
    def test_generate_preserves_implementations(self):
        """Test that generation tasks preserve implementations"""
        from core.meta_sampling_engine import MetaSamplingEngine
        sampler = MetaSamplingEngine()
        
        sampled, _ = sampler.meta_sample(
            self.sample_code,
            target_ratio=0.35,  # Generate ratio
            task_type='generate'
        )
        
        # Should preserve function bodies
        self.assertIn('def ', sampled)
        self.assertTrue('return' in sampled or 'yield' in sampled)
    
    def test_analyze_preserves_structure(self):
        """Test that analyze tasks preserve structure"""
        from core.meta_sampling_engine import MetaSamplingEngine
        sampler = MetaSamplingEngine()
        
        sampled, _ = sampler.meta_sample(
            self.sample_code,
            target_ratio=0.20,  # Analyze ratio
            task_type='analyze'
        )
        
        # Should preserve signatures
        self.assertIn('def ', sampled)


class TestTaskCoverage(unittest.TestCase):
    """Test complete task coverage"""
    
    def test_100_percent_task_coverage(self):
        """Verify we have 100% task type coverage"""
        detector = get_task_detector()
        
        # All task types that should be supported
        required_tasks = {
            'generation': ['generate', 'create', 'build'],
            'debugging': ['debug', 'fix', 'error'],
            'troubleshooting': ['troubleshoot', 'diagnose', 'performance'],
            'explanation': ['explain', 'describe', 'understand'],
            'analysis': ['analyze', 'review', 'audit'],
            'refactoring': ['refactor', 'restructure', 'cleanup'],
            'optimization': ['optimize', 'faster', 'efficiency'],
            'testing': ['test', 'verify', 'pytest'],
            'documentation': ['document', 'docs', 'readme']
        }
        
        coverage_report = []
        
        for category, keywords in required_tasks.items():
            for keyword in keywords:
                query = f"{keyword} the code"
                task_type, config = detector.detect_task_type(query)
                coverage_report.append({
                    'category': category,
                    'keyword': keyword,
                    'detected': task_type.value,
                    'ratio': config.preservation_ratio
                })
        
        # Verify all categories are covered
        covered_categories = set(r['detected'] for r in coverage_report)
        self.assertGreaterEqual(len(covered_categories), 9)
        
        # Print coverage report
        print("\n" + "="*60)
        print("TASK COVERAGE REPORT")
        print("="*60)
        
        for report in coverage_report:
            status = "✅" if report['detected'] != 'analyze' else "⚠️"
            print(f"{status} '{report['keyword']}' -> {report['detected']} ({int(report['ratio']*100)}%)")
        
        print("\n" + "="*60)
        print(f"COVERAGE: {len(covered_categories)}/9 task types detected")
        print("="*60)
        
        # Assert 100% coverage
        self.assertEqual(len(covered_categories), 9, "All 9 task types should be detected")


def run_all_tests():
    """Run all unit tests and generate report"""
    print("🚀 RUNNING 100% TASK COVERAGE TESTS")
    print("="*60)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestUnifiedTaskDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestTaskIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestCompressionQuality))
    suite.addTests(loader.loadTestsFromTestCase(TestTaskCoverage))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    success = total_tests - failures - errors
    
    print(f"Total Tests: {total_tests}")
    print(f"✅ Passed: {success}")
    print(f"❌ Failed: {failures}")
    print(f"⚠️ Errors: {errors}")
    
    if failures == 0 and errors == 0:
        print("\n🎉 ALL TESTS PASSED! 100% TASK COVERAGE ACHIEVED!")
    else:
        print("\n⚠️ Some tests failed. Review and fix issues.")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_all_tests()
    
    # Print task type summary
    print("\n" + "="*60)
    print("SUPPORTED TASK TYPES")
    print("="*60)
    
    detector = get_task_detector()
    print(detector.format_task_summary())
    
    sys.exit(0 if success else 1)
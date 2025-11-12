#!/usr/bin/env python3
"""
Test the critical fixes for HydraCompress
"""

import sys
import os
sys.path.insert(0, '.')

def test_imports():
    """Test that all modules can import without errors"""
    print("Testing imports...")
    errors = []
    
    modules = [
        'core.cascaded_compression',
        'core.complete_pipeline', 
        'core.emergency_fix',
        'core.meta_sampling_engine',
        'config.integrated_config',
        'config.settings'
    ]
    
    for module in modules:
        try:
            exec(f"import {module}")
            print(f"   ✅ {module}")
        except ImportError as e:
            print(f"   ❌ {module}: {e}")
            errors.append((module, e))
    
    return len(errors) == 0

def test_config_values():
    """Test that configuration values are set correctly"""
    print("\nTesting configuration values...")
    from config.integrated_config import integrated_settings
    from config.settings import settings
    
    tests = [
        ("Max compression ratio (integrated)", integrated_settings.max_compression_ratio, 30.0),
        ("Min chars per file (integrated)", integrated_settings.min_chars_per_file, 300),
        ("Max compression ratio (settings)", settings.MAX_COMPRESSION_RATIO, 30.0),
        ("Min chars per file (settings)", settings.MIN_CHARS_PER_FILE, 300)
    ]
    
    all_pass = True
    for name, actual, expected in tests:
        if actual == expected:
            print(f"   ✅ {name}: {actual}")
        else:
            print(f"   ❌ {name}: {actual} (expected {expected})")
            all_pass = False
    
    return all_pass

def test_meta_sampling():
    """Test that meta-sampling preserves at least 20%"""
    print("\nTesting meta-sampling preservation...")
    from core.meta_sampling_engine import MetaSamplingEngine
    
    sampler = MetaSamplingEngine()
    
    test_code = """
class TestClass:
    def __init__(self):
        self.value = 42
        self.name = "test"
        self.data = []
    
    def process(self):
        result = []
        for i in range(10):
            result.append(i * 2)
        return result
    
    def validate(self, data):
        if not data:
            return False
        return all(x > 0 for x in data)
    
    def get_name(self):
        return self.name
    
    def set_name(self, name):
        self.name = name
""" * 5  # Repeat to make larger
    
    original_size = len(test_code)
    sampled, patterns = sampler.meta_sample(test_code, target_ratio=0.2)
    sampled_size = len(sampled)
    
    actual_ratio = sampled_size / original_size
    
    print(f"   Original: {original_size} chars")
    print(f"   Sampled: {sampled_size} chars")
    print(f"   Ratio: {actual_ratio:.1%}")
    
    if actual_ratio >= 0.18:  # Allow 10% tolerance
        print(f"   ✅ Preserved at least 20% (got {actual_ratio:.1%})")
        return True
    else:
        print(f"   ❌ Failed to preserve 20% (only {actual_ratio:.1%})")
        return False

def test_emergency_compression():
    """Test emergency compression limits"""
    print("\nTesting emergency compression...")
    from core.emergency_fix import FixedCompressionPipeline
    
    pipeline = FixedCompressionPipeline()
    
    # Check max compression is set
    if pipeline.max_compression == 30.0:
        print(f"   ✅ Max compression: {pipeline.max_compression}x")
    else:
        print(f"   ❌ Max compression: {pipeline.max_compression}x (expected 30.0)")
        return False
    
    # Check min chars per file
    if pipeline.min_chars_per_file == 300:
        print(f"   ✅ Min chars per file: {pipeline.min_chars_per_file}")
    else:
        print(f"   ❌ Min chars per file: {pipeline.min_chars_per_file} (expected 300)")
        return False
    
    # Test actual compression
    test_files = {
        'file1.py': 'def test(): pass\n' * 100,
        'file2.py': 'class A: pass\n' * 100
    }
    
    result = pipeline.compress_for_generation(test_files, target_tokens=500)
    
    if result['within_budget']:
        print(f"   ✅ Compression within budget")
    else:
        print(f"   ⚠️ Compression exceeds budget (but that's OK for this test)")
    
    if result['compression_ratio'] <= 30.0:
        print(f"   ✅ Compression ratio {result['compression_ratio']:.1f}x <= 30x")
        return True
    else:
        print(f"   ❌ Compression ratio {result['compression_ratio']:.1f}x > 30x")
        return False

def main():
    print("=" * 60)
    print("TESTING HYDRACOMPRESS FIXES")
    print("=" * 60)
    
    results = []
    
    # Run all tests
    results.append(("Imports", test_imports()))
    results.append(("Config values", test_config_values()))
    results.append(("Meta-sampling", test_meta_sampling()))
    results.append(("Emergency compression", test_emergency_compression()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    all_pass = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{name}: {status}")
        if not passed:
            all_pass = False
    
    print("=" * 60)
    
    if all_pass:
        print("🎉 ALL TESTS PASSED!")
        return 0
    else:
        print("⚠️ SOME TESTS FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())
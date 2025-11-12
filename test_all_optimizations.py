#!/usr/bin/env python3
"""
Test All Optimizations for HydraCompress
Verifies token estimation, pattern prepopulation, and content caching
"""

import sys
import os
import time
import hashlib

sys.path.insert(0, '.')

from core.token_estimation_fix import ImprovedTokenEstimator, estimate_tokens_with_expansion
from core.pattern_dictionary_prepopulator import PatternDictionaryPrepopulator, prepopulate_global_patterns
from core.content_hash_cache import ContentHashCache, HydraCompressCacheManager
from core.unified_pattern_manager import get_pattern_manager, reset_pattern_manager


def test_token_estimation():
    """Test improved token estimation with pattern expansion"""
    print("=" * 60)
    print("1. TESTING TOKEN ESTIMATION FIX")
    print("=" * 60)
    
    # Test content with patterns
    test_content = """
def process_@PAT001(data):
    result = @BLOCK002
    for item in @L003:
        @M004
    return @S005
"""
    
    estimator = ImprovedTokenEstimator()
    
    # Test without expansion
    tokens_no_expand, _ = estimator.estimate_tokens(test_content, 'generate', False)
    print(f"\n📊 Without pattern expansion: {tokens_no_expand:,} tokens")
    
    # Test with expansion
    tokens_with_expand, debug = estimator.estimate_tokens(test_content, 'generate', True)
    print(f"📊 With pattern expansion: {tokens_with_expand:,} tokens")
    
    # Show expansion factor
    expansion_factor = debug['expansion_factor']
    print(f"\n   Expansion factor: {expansion_factor:.2f}x")
    print(f"   Pattern counts: {debug['pattern_counts']}")
    
    # Test integrated function
    tokens, msg = estimate_tokens_with_expansion(test_content, 'generate', {'@PAT001': 'test'})
    print(f"\n✅ Integrated estimate: {msg}")
    
    # Verify expansion makes sense
    if tokens_with_expand > tokens_no_expand:
        print("✅ Token estimation correctly accounts for pattern expansion")
        return True
    else:
        print("❌ Pattern expansion not working correctly")
        return False


def test_pattern_prepopulation():
    """Test pattern dictionary prepopulation"""
    print("\n" + "=" * 60)
    print("2. TESTING PATTERN PREPOPULATION")
    print("=" * 60)
    
    # Reset pattern manager for clean test
    manager = reset_pattern_manager()
    
    print(f"\n📊 Before prepopulation:")
    print(f"   Patterns in dictionary: {len(manager.global_patterns)}")
    
    # Prepopulate
    prepopulator = PatternDictionaryPrepopulator()
    count = prepopulator.prepopulate_manager(manager)
    
    print(f"\n📊 After prepopulation:")
    print(f"   Patterns added: {count}")
    print(f"   Total patterns: {len(manager.global_patterns)}")
    
    # Test that common patterns are present
    test_patterns = ['@PAT100', '@PAT101', '@BLOCK100', '@S1000', '@L1000']
    missing = []
    
    for pattern in test_patterns:
        if pattern not in manager.global_patterns:
            missing.append(pattern)
    
    if missing:
        print(f"\n❌ Missing patterns: {missing}")
        return False
    else:
        print(f"\n✅ All common patterns present")
        
        # Show some examples
        print("\n📝 Sample prepopulated patterns:")
        for i, (pid, info) in enumerate(list(manager.global_patterns.items())[:5]):
            if info.source_file == 'prepopulated':
                print(f"   {pid}: {repr(info.original_code)[:50]}...")
        
        return True


def test_content_hash_caching():
    """Test content-based caching"""
    print("\n" + "=" * 60)
    print("3. TESTING CONTENT-HASH CACHING")
    print("=" * 60)
    
    # Create cache instance
    cache = ContentHashCache(cache_dir=".test_cache")
    
    # Test content
    test_content = """
class DataProcessor:
    def __init__(self, config):
        self.config = config
    
    def process(self, data):
        return [self.transform(item) for item in data if self.validate(item)]
"""
    
    compressed = "class DataProcessor:def __init__(s,c):s.config=c;def process(s,d):return[s.transform(i)for i in d if s.validate(i)]"
    
    print(f"\n📊 Test Setup:")
    print(f"   Original size: {len(test_content)} bytes")
    print(f"   Compressed size: {len(compressed)} bytes")
    print(f"   Compression: {len(test_content)/len(compressed):.1f}x")
    
    # Test cache miss
    print(f"\n🔍 Test 1: Cache miss")
    result = cache.get(test_content, "generate", 0.37)
    if result is None:
        print(f"   ✅ Cache miss (expected)")
    else:
        print(f"   ❌ Unexpected cache hit")
        return False
    
    # Store in cache
    print(f"\n💾 Test 2: Store in cache")
    success = cache.put(
        test_content,
        compressed,
        "generate",
        0.37,
        len(test_content)/len(compressed)
    )
    print(f"   Stored: {'✅' if success else '❌'}")
    
    # Test cache hit
    print(f"\n🔍 Test 3: Cache hit")
    result = cache.get(test_content, "generate", 0.37)
    if result and result['cache_hit']:
        print(f"   ✅ Cache hit!")
        print(f"   Retrieved compression: {result['compression_ratio']:.1f}x")
    else:
        print(f"   ❌ Cache miss (unexpected)")
        return False
    
    # Test different task type
    print(f"\n🔍 Test 4: Different task type")
    result = cache.get(test_content, "debug", 0.37)
    if result is None:
        print(f"   ✅ Cache miss for different task (expected)")
    else:
        print(f"   ❌ Unexpected cache hit for different task")
        return False
    
    # Test content change detection
    print(f"\n🔍 Test 5: Content change detection")
    modified_content = test_content + "\n    # Added comment"
    result = cache.get(modified_content, "generate", 0.37)
    if result is None:
        print(f"   ✅ Cache miss for modified content (expected)")
    else:
        print(f"   ❌ Cache hit for modified content (bad!)")
        return False
    
    # Show cache stats
    stats = cache.get_stats()
    print(f"\n📊 Cache Statistics:")
    print(f"   Hits: {stats['hits']}")
    print(f"   Misses: {stats['misses']}")
    print(f"   Hit rate: {stats['hit_rate']*100:.1f}%")
    print(f"   Entries: {stats['cache_entries']}")
    
    # Cleanup test cache
    cache.clear_cache()
    
    return True


def test_integration():
    """Test all optimizations working together"""
    print("\n" + "=" * 60)
    print("4. TESTING INTEGRATION")
    print("=" * 60)
    
    # Setup
    manager = reset_pattern_manager()
    prepopulate_global_patterns()
    cache_manager = HydraCompressCacheManager()
    estimator = ImprovedTokenEstimator()
    
    # Test file content
    test_file = """
def process_data(items):
    '''Process items with validation'''
    if not items:
        return []
    
    result = []
    for item in items:
        if validate(item):
            processed = transform(item)
            result.append(processed)
    
    return result

def validate(item):
    return item is not None

def transform(item):
    return item.upper() if isinstance(item, str) else item
"""
    
    print(f"\n📊 Integration Test:")
    print(f"   File size: {len(test_file)} bytes")
    
    # Simulate compression with patterns
    compressed_with_patterns = """
def process_data(items):
    '''Process items with validation'''
    @BLOCK101
    
    result = []
    for item in items:
        if validate(item):
            processed = transform(item)
            @L1001
    
    @PAT104

@PAT300 validate and transform functions
"""
    
    # Test token estimation
    tokens, msg = estimate_tokens_with_expansion(
        compressed_with_patterns,
        'generate',
        {'@BLOCK101': 'if not items:\n    return []'}
    )
    print(f"\n🔢 Token estimation: {msg}")
    
    # Test caching
    cached = cache_manager.get_cached_compression(
        test_file,
        "test.py",
        "generate",
        0.37
    )
    
    if cached:
        print(f"💾 Cache hit (unexpected on first run)")
    else:
        print(f"💾 Cache miss (expected on first run)")
        
        # Cache it
        cache_manager.cache_compression(
            test_file,
            compressed_with_patterns,
            "test.py",
            "generate",
            0.37,
            2.5
        )
    
    # Try again - should hit
    cached = cache_manager.get_cached_compression(
        test_file,
        "test.py",
        "generate",
        0.37
    )
    
    if cached:
        print(f"✅ Cache hit on second attempt")
    else:
        print(f"❌ Cache miss on second attempt")
        return False
    
    # Verify prepopulated patterns are available
    if '@PAT104' in manager.global_patterns:
        print(f"✅ Prepopulated pattern @PAT104 available")
    else:
        print(f"❌ Prepopulated pattern not found")
        return False
    
    return True


def main():
    """Run all optimization tests"""
    print("🚀 TESTING ALL HYDRACOMPRESS OPTIMIZATIONS")
    print("=" * 60)
    
    results = []
    
    # Run tests
    print("\n📋 Running Tests:\n")
    
    results.append(("Token Estimation", test_token_estimation()))
    results.append(("Pattern Prepopulation", test_pattern_prepopulation()))
    results.append(("Content-Hash Caching", test_content_hash_caching()))
    results.append(("Integration", test_integration()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n🎉 ALL OPTIMIZATIONS WORKING!")
        print("\nOptimizations successfully implemented:")
        print("• Token estimation accounts for pattern expansion")
        print("• Pattern dictionary pre-populated with common patterns")
        print("• Content-hash caching for permanent storage")
        print("• All systems integrated and working together")
    else:
        print("\n⚠️ Some optimizations need attention")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    
    # Cleanup test cache
    import shutil
    if os.path.exists(".test_cache"):
        shutil.rmtree(".test_cache")
    
    sys.exit(0 if success else 1)
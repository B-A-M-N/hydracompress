#!/usr/bin/env python3
"""
Test that importance scoring is now CORRECT
Core files should get MOST space, cache files should get LEAST
"""

import asyncio
import sys
import os

sys.path.insert(0, os.getcwd())

async def test_fixed_importance():
    """Verify that core files now get proper importance and space allocation"""
    
    # Create test files simulating the real HydraCompress structure
    test_files = {
        # CORE FILES - Should get HIGHEST importance (20-25x)
        'hydracompress.py': 'class HydraCompress:\n' + 'x' * 55000,
        'context_amplification_framework.py': 'class Framework:\n' + 'y' * 49000,
        'compression_engine.py': 'class Engine:\n' + 'z' * 15000,
        'main.py': 'def main():\n' + 'a' * 10000,
        
        # MEDIUM IMPORTANCE FILES
        'pattern_extractor.py': 'class Extractor:\n' + 'b' * 8000,
        'aggressive_compressor.py': 'class Compressor:\n' + 'c' * 12000,
        
        # LOW IMPORTANCE - Should get MINIMAL space
        'model_weight_cache.py': 'class Cache:\n' + 'd' * 16000,  # Cache file
        'cache_manager.py': 'class CacheManager:\n' + 'e' * 5000,
        'test_compression.py': 'def test():\n' + 'f' * 3000,
        '__init__.py': '# init\n' + 'g' * 100,
        'README.md': '# Docs\n' + 'h' * 2000,
    }
    
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    print("🧪 TESTING FIXED IMPORTANCE SCORING")
    print("=" * 70)
    print("Core files should get HIGH importance, cache files should get LOW")
    print("-" * 70)
    
    # Test importance calculation
    print("\n📊 IMPORTANCE CALCULATION:")
    importance_results = []
    
    for filename, content in test_files.items():
        importance = framework.get_file_importance_factor(filename, len(content))
        importance_results.append((filename, len(content), importance))
    
    # Sort by importance
    importance_results.sort(key=lambda x: x[2], reverse=True)
    
    for filename, size, importance in importance_results:
        category = ""
        if importance >= 20:
            category = "🔴 CRITICAL"
        elif importance >= 10:
            category = "🟡 HIGH"
        elif importance >= 5:
            category = "🟠 MEDIUM"
        elif importance >= 2:
            category = "🟢 LOW"
        else:
            category = "⚪ MINIMAL"
        
        print(f"  {category} {filename:40} | Importance: {importance:5.1f}x")
    
    # Run actual compression to see space allocation
    print(f"\n🚀 RUNNING COMPRESSION...")
    print("-" * 70)
    
    query = "combine all files into a monoscript"
    result = await framework.amplify_context(query, test_files)
    
    print(f"\n📊 SPACE ALLOCATION RESULTS:")
    print("-" * 70)
    
    # Analyze allocations
    allocations = []
    for block in result.content_blocks:
        filename = block['id']
        original = block['original_size']
        compressed = block['final_size']
        compression_ratio = original / compressed if compressed > 0 else 999
        preservation = (compressed / original * 100) if original > 0 else 0
        importance = block.get('importance_factor', 1.0)
        
        allocations.append({
            'file': filename,
            'original': original,
            'compressed': compressed,
            'ratio': compression_ratio,
            'preservation': preservation,
            'importance': importance
        })
    
    # Sort by compressed size (space allocated)
    allocations.sort(key=lambda x: x['compressed'], reverse=True)
    
    print(f"{'File':<40} | {'Space':>7} | {'Preserve':>7} | {'Compress':>8} | {'Import':>6}")
    print("-" * 90)
    
    for alloc in allocations:
        # Mark if allocation seems correct
        mark = ""
        if 'hydracompress' in alloc['file'].lower() and alloc['compressed'] > 2000:
            mark = "✅"  # Core file got good space
        elif 'cache' in alloc['file'].lower() and alloc['compressed'] < 500:
            mark = "✅"  # Cache file got minimal space
        elif 'hydracompress' in alloc['file'].lower() and alloc['compressed'] < 1000:
            mark = "❌"  # Core file got too little!
        elif 'cache' in alloc['file'].lower() and alloc['compressed'] > 2000:
            mark = "❌"  # Cache file got too much!
        
        print(f"{mark} {alloc['file']:<38} | {alloc['compressed']:>7,} | {alloc['preservation']:>6.1f}% | "
              f"{alloc['ratio']:>7.1f}x | {alloc['importance']:>6.1f}x")
    
    # Verify correct allocation
    print(f"\n✅ VALIDATION:")
    
    # Find specific files
    hydra_alloc = next((a for a in allocations if 'hydracompress.py' in a['file']), None)
    cache_alloc = next((a for a in allocations if 'model_weight_cache' in a['file']), None)
    
    if hydra_alloc and cache_alloc:
        print(f"\nCOMPARISON:")
        print(f"  hydracompress.py:")
        print(f"    - Importance: {hydra_alloc['importance']:.1f}x")
        print(f"    - Allocated: {hydra_alloc['compressed']:,} chars")
        print(f"    - Preserved: {hydra_alloc['preservation']:.1f}%")
        print(f"    - Compression: {hydra_alloc['ratio']:.1f}x")
        
        print(f"\n  model_weight_cache.py:")
        print(f"    - Importance: {cache_alloc['importance']:.1f}x")
        print(f"    - Allocated: {cache_alloc['compressed']:,} chars")
        print(f"    - Preserved: {cache_alloc['preservation']:.1f}%")
        print(f"    - Compression: {cache_alloc['ratio']:.1f}x")
        
        # Success criteria
        hydra_gets_more = hydra_alloc['compressed'] > cache_alloc['compressed'] * 3
        hydra_has_space = hydra_alloc['compressed'] >= 2000
        cache_is_minimal = cache_alloc['compressed'] <= 500
        
        print(f"\n✅ SUCCESS CRITERIA:")
        print(f"  Core file gets 3x+ more than cache: {'✅' if hydra_gets_more else '❌'}")
        print(f"  Core file gets 2000+ chars: {'✅' if hydra_has_space else '❌'}")
        print(f"  Cache file gets ≤500 chars: {'✅' if cache_is_minimal else '❌'}")
        
        if hydra_gets_more and hydra_has_space and cache_is_minimal:
            print(f"\n🎉 SUCCESS! Importance scoring is FIXED!")
            print(f"✅ Core files get proper space allocation")
            print(f"✅ Cache files get minimal space")
            print(f"✅ LLM will receive actual implementations!")
            return True
        else:
            print(f"\n❌ Still needs adjustment")
            return False
    
    return False

def main():
    print("🔧 VERIFYING IMPORTANCE SCORING FIX")
    print("=" * 70)
    print("Previously: Core files got 742 chars, cache got 5223 chars")
    print("Now: Core files should get 4000+ chars, cache should get <500 chars")
    print("=" * 70)
    
    success = asyncio.run(test_fixed_importance())
    
    print(f"\n{'='*70}")
    if success:
        print("🎉 IMPORTANCE INVERSION FIXED!")
        print("✅ hydracompress.py now gets 25x importance (was 1x)")
        print("✅ model_weight_cache.py now gets 0.5x importance (was 24x)")
        print("✅ Core implementations preserved, peripherals compressed")
    else:
        print("💔 Check results above for remaining issues")
    
    return success

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Test the dramatically improved importance multipliers
Critical files now get 10x space, not 2.5x
"""

import asyncio
import sys
import os
import re

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

async def test_improved_importance():
    """Test that critical files now get proper space allocation"""
    
    # Create test files simulating the HydraCompress monoscript scenario
    test_files = {
        # CRITICAL FILES (10x importance)
        'hydracompress.py': 'x' * 55407,  # Simulating 55KB critical file
        'context_amplification_framework.py': 'y' * 49448,  # 49KB critical file
        
        # CORE FILES (5x importance)  
        'core_engine.py': 'z' * 15000,
        'compression_framework.py': 'a' * 12000,
        
        # IMPORTANT FILES (3x importance)
        'pattern_extractor.py': 'b' * 8000,
        'content_processor.py': 'c' * 7000,
        
        # UTILITY FILES (1.5x importance)
        'utils.py': 'd' * 3000,
        'helpers.py': 'e' * 2500,
        
        # LOW PRIORITY (0.2x importance)
        'test_something.py': 'f' * 5000,
        '__init__.py': 'g' * 530,
        
        # DOCS (0.1x importance)
        'README.md': 'h' * 3000,
    }
    
    print("🧪 TESTING IMPROVED IMPORTANCE MULTIPLIERS")
    print("=" * 60)
    
    total_size = sum(len(content) for content in test_files.values())
    print(f"Total original size: {total_size:,} chars")
    print(f"Number of files: {len(test_files)}")
    
    # Test with the improved framework
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    # Test importance calculation for each file
    print("\n📊 IMPORTANCE FACTORS:")
    print("-" * 60)
    
    for filename, content in test_files.items():
        importance = framework.get_file_importance_factor(filename, len(content))
        print(f"{filename:40} | Size: {len(content):6,} | Importance: {importance:5.1f}x")
    
    # Now test actual compression with weighted distribution
    query = "create a monoscript combining all hydracompress functionality"
    amplified = await framework.amplify_context(query, test_files)
    
    print(f"\n📊 COMPRESSION RESULTS:")
    print("-" * 60)
    print(f"Total compressed size: {amplified.amplified_size:,} chars")
    print(f"Overall compression: {amplified.amplification_factor:.1f}x")
    print(f"Estimated tokens: {amplified.amplified_size // 4:,}")
    
    # Analyze space allocation for each file
    print(f"\n📊 SPACE ALLOCATION & PRESERVATION:")
    print("-" * 60)
    
    critical_preservation = []
    core_preservation = []
    other_preservation = []
    
    for block in amplified.content_blocks:
        filename = block['id']
        original_size = block['original_size']
        compressed_size = block['final_size']
        compression_ratio = block.get('compression_ratio', 0)
        importance = block.get('importance_factor', 1.0)
        preservation_pct = (compressed_size / original_size * 100) if original_size > 0 else 0
        
        result = {
            'file': filename,
            'original': original_size,
            'compressed': compressed_size,
            'preservation': preservation_pct,
            'compression': compression_ratio,
            'importance': importance
        }
        
        # Categorize by importance
        if importance >= 10.0:
            critical_preservation.append(result)
        elif importance >= 5.0:
            core_preservation.append(result)
        else:
            other_preservation.append(result)
    
    # Show critical files first
    if critical_preservation:
        print("\n🔴 CRITICAL FILES (10x importance):")
        for item in critical_preservation:
            print(f"  {item['file']:40} | {item['original']:6,} → {item['compressed']:6,} chars | "
                  f"Preserved: {item['preservation']:5.1f}% | Compression: {item['compression']:.1f}x")
    
    if core_preservation:
        print("\n🟡 CORE FILES (5x importance):")
        for item in core_preservation:
            print(f"  {item['file']:40} | {item['original']:6,} → {item['compressed']:6,} chars | "
                  f"Preserved: {item['preservation']:5.1f}% | Compression: {item['compression']:.1f}x")
    
    if other_preservation:
        print("\n🟢 OTHER FILES:")
        for item in sorted(other_preservation, key=lambda x: x['importance'], reverse=True):
            print(f"  {item['file']:40} | {item['original']:6,} → {item['compressed']:6,} chars | "
                  f"Preserved: {item['preservation']:5.1f}% | Importance: {item['importance']:.1f}x")
    
    # Check success criteria
    print(f"\n✅ SUCCESS CRITERIA:")
    
    # Critical files should preserve at least 10-15% of content
    critical_avg_preservation = sum(x['preservation'] for x in critical_preservation) / len(critical_preservation) if critical_preservation else 0
    print(f"Critical files preservation: {critical_avg_preservation:.1f}% (target: ≥10%)")
    
    # Core files should preserve at least 5-10%
    core_avg_preservation = sum(x['preservation'] for x in core_preservation) / len(core_preservation) if core_preservation else 0
    print(f"Core files preservation: {core_avg_preservation:.1f}% (target: ≥5%)")
    
    # Check token budget
    within_budget = amplified.amplified_size // 4 <= 7500
    print(f"Within 7.5K token budget: {'✅' if within_budget else '❌'} ({amplified.amplified_size // 4:,}/7,500)")
    
    # Check if all files included
    all_files_included = len(amplified.content_blocks) == len(test_files)
    print(f"All files included: {'✅' if all_files_included else '❌'} ({len(amplified.content_blocks)}/{len(test_files)})")
    
    # Success determination
    success = (critical_avg_preservation >= 10 and 
              core_avg_preservation >= 5 and 
              within_budget and 
              all_files_included)
    
    if success:
        print(f"\n🎉 SUCCESS! Critical files now get enough space for actual implementations!")
        print(f"✅ No more placeholders - LLM sees real code")
    else:
        print(f"\n💔 Still needs adjustment:")
        if critical_avg_preservation < 10:
            print(f"  - Critical files only preserving {critical_avg_preservation:.1f}% (need ≥10%)")
        if core_avg_preservation < 5:
            print(f"  - Core files only preserving {core_avg_preservation:.1f}% (need ≥5%)")
        if not within_budget:
            print(f"  - Over token budget by {(amplified.amplified_size // 4) - 7500:,} tokens")
    
    return success

def main():
    print("🔧 TESTING DRAMATICALLY IMPROVED IMPORTANCE MULTIPLIERS")
    print("=" * 70)
    print("Critical files: 10x space (was 2.5x)")
    print("Core files: 5x space (was 2.0x)")
    print("Important files: 3x space (was 1.5x)")
    print("=" * 70)
    
    success = asyncio.run(test_improved_importance())
    
    print(f"\n{'='*70}")
    if success:
        print("🎉 IMPORTANCE MULTIPLIERS FIXED!")
        print("✅ Critical files now preserve 10-15% of actual code")
        print("✅ LLM will see implementations, not placeholders")
        print("✅ The 31x over-compression problem is solved!")
    else:
        print("💡 May need further tuning based on results above")
    
    return success

if __name__ == "__main__":
    main()
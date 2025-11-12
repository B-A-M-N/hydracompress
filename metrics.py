#!/usr/bin/env python3
"""
Simple metrics command - run this to see compression metrics clearly
Usage: python3 metrics.py [filename]
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.hydracompress import HydraCompress
from pathlib import Path

def show_metrics_for_file(filepath: str):
    """Show compression metrics for a specific file"""
    
    # Read file
    try:
        with open(filepath, 'r') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Error reading {filepath}: {e}")
        return
    
    filename = Path(filepath).name
    
    print("\n" + "="*80)
    print(f"📊 COMPRESSION METRICS FOR: {filename}")
    print("="*80)
    print(f"📄 File: {filepath}")
    print(f"📏 Original Size: {len(content):,} characters")
    print("-"*80)
    
    # Compress
    print("\n⚙️  Compressing...")
    hydra = HydraCompress(enable_integrated_features=False)
    result = hydra.compress(content, filename=filename)
    
    # Display results clearly
    print("\n" + "="*80)
    print("📊 FINAL METRICS")
    print("="*80)
    
    # Character metrics
    print("\n📝 CHARACTERS:")
    print(f"  Before:     {result['original_size']:>10,} chars")
    print(f"  After:      {result['compressed_size']:>10,} chars")
    print(f"  Ratio:      {result['compression_ratio']:>10.2f}x")
    print(f"  Saved:      {result['original_size'] - result['compressed_size']:>10,} chars")
    print(f"  Retained:   {result['compressed_size']/result['original_size']*100:>10.1f}%")
    
    # Token metrics (if available)
    if 'original_tokens' in result:
        print("\n🔤 TOKENS:")
        print(f"  Before:     {result['original_tokens']:>10,} tokens")
        print(f"  After:      {result['compressed_tokens']:>10,} tokens")
        token_ratio = result['original_tokens'] / max(1, result['compressed_tokens'])
        print(f"  Ratio:      {token_ratio:>10.2f}x")
    
    # Fidelity scores
    if 'fidelity' in result:
        print("\n🎯 FIDELITY:")
        fidelity = result['fidelity']
        print(f"  Syntactic:  {fidelity.get('syntactic', 0)*100:>10.1f}% (target: 75%)")
        print(f"  Semantic:   {fidelity.get('semantic', 0)*100:>10.1f}% (target: 85%)")
        print(f"  Functional: {fidelity.get('functional', 0)*100:>10.1f}% (target: 80%)")
    
    # Stage breakdown
    if 'stage_ratios' in result:
        print("\n📈 STAGES:")
        for stage, ratio in result['stage_ratios'].items():
            if isinstance(ratio, (int, float)):
                print(f"  {stage:20s} {ratio:>10.2f}x")
    
    # Safety assessment
    print("\n🛡️  SAFETY:")
    ratio = result['compression_ratio']
    retention = result['compressed_size']/result['original_size']*100
    
    if ratio <= 2.0 and retention >= 50:
        print("  ✅ SAFE - Within recommended limits")
    elif ratio <= 5.0 and retention >= 30:
        print("  ⚠️  MODERATE - Monitor carefully")
    else:
        print("  ❌ AGGRESSIVE - Risk of content loss")
    
    print("\n" + "="*80)
    
    # Visual bar
    bar_length = 50
    filled = int(bar_length * retention / 100)
    bar = '█' * filled + '░' * (bar_length - filled)
    print(f"[{bar}] {retention:.1f}% content retained")
    print("="*80)

def show_test_metrics():
    """Show metrics for test content"""
    
    test_content = '''
def example_function():
    """This is a test function"""
    data = []
    for i in range(100):
        data.append(i * 2)
    return data

class TestClass:
    def __init__(self):
        self.value = 0
    
    def process(self):
        return self.value * 2
''' * 5  # Repeat for more content
    
    print("\n" + "="*80)
    print("📊 TEST COMPRESSION METRICS")
    print("="*80)
    print(f"📏 Test Content: {len(test_content):,} characters")
    print("-"*80)
    
    # Compress
    print("\n⚙️  Compressing test content...")
    hydra = HydraCompress(enable_integrated_features=False)
    result = hydra.compress(test_content, filename="test.py")
    
    # Quick summary
    print("\n📊 QUICK SUMMARY:")
    print(f"  {result['original_size']:,} chars → {result['compressed_size']:,} chars")
    print(f"  Compression: {result['compression_ratio']:.2f}x")
    print(f"  Retained: {result['compressed_size']/result['original_size']*100:.1f}%")
    
    if result['compression_ratio'] <= 2.0:
        print("  ✅ Safe compression")
    else:
        print("  ⚠️  Monitor compression")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # File provided
        filepath = sys.argv[1]
        if os.path.exists(filepath):
            show_metrics_for_file(filepath)
        else:
            print(f"❌ File not found: {filepath}")
            print("\nUsage: python3 metrics.py [filename]")
    else:
        # No file, show test metrics
        print("No file provided, showing test metrics...")
        print("Usage: python3 metrics.py [filename]")
        show_test_metrics()
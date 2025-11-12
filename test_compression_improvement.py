#!/usr/bin/env python3
"""
Test improved compression ratios with dynamic pattern detection
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from core.dynamic_pattern_detector import DynamicPatternDetector

def test_compression_on_real_file():
    """Test compression on the import_deduplicator.py file"""
    
    print("🧪 TESTING IMPROVED COMPRESSION RATIOS")
    print("=" * 70)
    
    # Read the actual import_deduplicator.py file
    with open('core/import_deduplicator.py', 'r') as f:
        content = f.read()
    
    print(f"📄 Testing on: import_deduplicator.py")
    print(f"   Original size: {len(content):,} chars")
    print()
    
    # Test different compression modes
    modes = ['conservative', 'balanced', 'aggressive']
    
    for mode in modes:
        print(f"📊 Mode: {mode.upper()}")
        print("-" * 40)
        
        detector = DynamicPatternDetector()
        
        # Analyze the file
        analysis = detector.analyze_codebase(content)
        print(f"   Duplication ratio: {analysis['duplication_ratio']:.1%}")
        print(f"   Suggested thresholds: freq={analysis['suggested_min_frequency']}, len={analysis['suggested_min_length']}")
        
        # Detect patterns with the specified mode
        patterns = detector.detect_patterns(content, adaptive=True, mode=mode)
        print(f"   Patterns found: {len(patterns)}")
        
        # Show top 5 patterns
        if patterns:
            print("   Top patterns:")
            for i, pattern in enumerate(patterns[:5]):
                preview = pattern.content[:30].replace('\n', '\\n')
                if len(pattern.content) > 30:
                    preview += '...'
                print(f"     {i+1}. {pattern.pattern_type}: '{preview}' (×{pattern.frequency}, saves {pattern.savings})")
        
        # Apply patterns
        compressed, pattern_dict, savings = detector.apply_patterns(content, patterns, verbose=False)
        
        compression_ratio = len(content) / max(1, len(compressed))
        print(f"\n   Results:")
        print(f"     Compressed: {len(compressed):,} chars")
        print(f"     Savings: {savings:,} chars")
        print(f"     Compression ratio: {compression_ratio:.1f}x")
        print(f"     Reduction: {(1 - len(compressed)/len(content)) * 100:.1f}%")
        print()
    
    # Test with very aggressive custom settings
    print("📊 Mode: ULTRA-AGGRESSIVE (Custom)")
    print("-" * 40)
    
    detector = DynamicPatternDetector()
    # Force very low thresholds
    patterns = detector.detect_patterns(content, adaptive=False, mode='aggressive')
    
    # Manually detect with even lower thresholds
    all_patterns = []
    all_patterns.extend(detector._detect_line_patterns(content, min_freq=2, min_length=5))
    all_patterns.extend(detector._detect_expression_patterns(content, min_freq=2, min_length=5))
    all_patterns.extend(detector._detect_string_patterns(content, min_freq=2))
    
    # Sort by savings
    all_patterns.sort(key=lambda p: p.savings, reverse=True)
    
    print(f"   Patterns found: {len(all_patterns)}")
    
    # Apply patterns
    compressed, pattern_dict, savings = detector.apply_patterns(content, all_patterns[:100], verbose=False)  # Limit to top 100
    
    compression_ratio = len(content) / max(1, len(compressed))
    print(f"\n   Results:")
    print(f"     Compressed: {len(compressed):,} chars")
    print(f"     Savings: {savings:,} chars")
    print(f"     Compression ratio: {compression_ratio:.1f}x")
    print(f"     Reduction: {(1 - len(compressed)/len(content)) * 100:.1f}%")
    
    print("\n" + "=" * 70)
    
    # Check if we achieved better compression
    if compression_ratio > 1.5:
        print("✅ IMPROVED COMPRESSION ACHIEVED!")
        return True
    else:
        print("⚠️ Compression still needs improvement")
        # Analyze why compression is low
        print("\n🔍 Analysis:")
        lines = content.split('\n')
        line_counts = Counter(lines)
        duplicates = [(line, count) for line, count in line_counts.items() if count > 1]
        print(f"   Total lines: {len(lines)}")
        print(f"   Lines with duplicates: {len(duplicates)}")
        if duplicates:
            print("   Most duplicated lines:")
            for line, count in sorted(duplicates, key=lambda x: x[1], reverse=True)[:5]:
                preview = line.strip()[:50]
                print(f"     '{preview}' (×{count})")
        return False

from collections import Counter

if __name__ == "__main__":
    success = test_compression_on_real_file()
    sys.exit(0 if success else 1)
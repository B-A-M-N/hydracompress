#!/usr/bin/env python3
"""
Test improved pattern detection that avoids token duplication
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from core.dynamic_pattern_detector import DynamicPatternDetector

def test_pattern_token_prevention():
    """Test that patterns don't create massive token duplication"""
    
    print("🧪 TESTING IMPROVED PATTERN DETECTION")
    print("=" * 70)
    
    # Create test content with lots of whitespace and simple lines
    test_content = """
def function1():
    """
    test_content += "    \n" * 100  # 100 lines of just indentation
    test_content += """
    return True

def function2():
    """
    test_content += "    \n" * 100  # Another 100 lines
    test_content += """
    return False
    
"""
    test_content += '"""docstring"""\n' * 50  # 50 docstrings
    
    print(f"📄 Test content:")
    print(f"   Total lines: {len(test_content.split(chr(10)))}")
    print(f"   Total chars: {len(test_content):,}")
    
    # Count actual duplications
    from collections import Counter
    lines = test_content.split('\n')
    line_counts = Counter(lines)
    
    print(f"\n📊 Duplication analysis:")
    for line, count in sorted(line_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
        if line.strip():
            preview = line[:30]
        else:
            preview = f"<{len(line)} spaces>"
        print(f"   '{preview}': {count} times")
    
    # Test pattern detection
    detector = DynamicPatternDetector()
    patterns = detector.detect_patterns(test_content, adaptive=True, mode='aggressive')
    
    print(f"\n🔍 Patterns detected: {len(patterns)}")
    for i, pattern in enumerate(patterns[:10]):
        preview = pattern.content[:30].replace('\n', '\\n').replace('    ', '<4sp>')
        if len(pattern.content) > 30:
            preview += '...'
        print(f"   {i+1}. {pattern.token}: '{preview}' (×{pattern.frequency}, saves {pattern.savings})")
    
    # Apply patterns
    compressed, pattern_dict, savings = detector.apply_patterns(test_content, patterns, verbose=False)
    
    print(f"\n📈 Compression results:")
    print(f"   Original: {len(test_content):,} chars")
    print(f"   Compressed: {len(compressed):,} chars")
    print(f"   Savings: {savings:,} chars")
    print(f"   Compression ratio: {len(test_content) / max(1, len(compressed)):.1f}x")
    
    # Check for token duplication in compressed output
    compressed_lines = compressed.split('\n')
    compressed_counts = Counter(compressed_lines)
    
    print(f"\n⚠️ Token duplication check:")
    token_explosion = False
    for line, count in sorted(compressed_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        if any(token in line for token in pattern_dict.keys()) and count > 50:
            print(f"   WARNING: '{line[:30]}' appears {count} times")
            token_explosion = True
    
    if not token_explosion:
        print("   ✅ No excessive token duplication detected!")
    
    # Test on more realistic code
    print("\n" + "=" * 70)
    print("📄 Testing on realistic Python code:")
    
    realistic_code = '''
class DataProcessor:
    """Process data efficiently"""
    
    def __init__(self):
        self.data = []
        self.cache = {}
        
    def process(self, item):
        """Process an item"""
        if item in self.cache:
            return self.cache[item]
        result = self._compute(item)
        self.cache[item] = result
        return result
''' * 10  # Repeat 10 times
    
    detector2 = DynamicPatternDetector()
    patterns2 = detector2.detect_patterns(realistic_code, adaptive=True, mode='balanced')
    compressed2, pattern_dict2, savings2 = detector2.apply_patterns(realistic_code, patterns2, verbose=False)
    
    print(f"   Original: {len(realistic_code):,} chars")
    print(f"   Compressed: {len(compressed2):,} chars")
    print(f"   Compression ratio: {len(realistic_code) / max(1, len(compressed2)):.1f}x")
    
    # Check for token duplication
    compressed_lines2 = compressed2.split('\n')
    compressed_counts2 = Counter(compressed_lines2)
    max_duplication = max(compressed_counts2.values()) if compressed_counts2 else 0
    
    print(f"   Max line duplication in output: {max_duplication}")
    
    if max_duplication < 50:
        print("   ✅ Token duplication under control!")
        return True
    else:
        print("   ⚠️ Still some token duplication issues")
        return False

if __name__ == "__main__":
    success = test_pattern_token_prevention()
    if success:
        print("\n✅ PATTERN IMPROVEMENTS WORKING!")
    else:
        print("\n❌ More improvements needed")
    sys.exit(0 if success else 1)
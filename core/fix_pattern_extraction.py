#!/usr/bin/env python3
"""
Fix pattern extraction to find MANY patterns, not just 1
"""

import re
from typing import Dict, List, Tuple
from collections import Counter

class FixedPatternExtractor:
    """
    Extract MANY patterns from code
    """
    
    def __init__(self):
        self.MIN_PATTERN_LENGTH = 5   # SUPER low threshold
        self.MIN_OCCURRENCES = 2      # Only need 2 occurrences
        self.FUZZY_MATCH = True        # Allow fuzzy matching
    
    def extract_all_patterns(self, content: str) -> Dict[str, str]:
        """
        Extract ALL types of patterns
        """
        patterns = {}
        pattern_id = 0
        
        # 1. Find ALL repeated lines
        lines = content.split('\n')
        line_counts = Counter(lines)
        
        for line, count in line_counts.items():
            if count >= 2 and len(line.strip()) >= self.MIN_PATTERN_LENGTH:
                pattern_id += 1
                patterns[f"@LINE{pattern_id:04d}"] = line
        
        # 2. Find ALL repeated functions
        func_pattern = r'(def\s+\w+\s*\([^)]*\):[^\n]*(?:\n(?:    |\t)[^\n]+)*)'
        functions = re.findall(func_pattern, content)
        func_counts = Counter(functions)
        
        for func, count in func_counts.items():
            if count >= 2:
                pattern_id += 1
                patterns[f"@FUNC{pattern_id:04d}"] = func
        
        # 3. Find ALL repeated imports
        import_lines = [l for l in lines if l.strip().startswith(('import ', 'from '))]
        import_counts = Counter(import_lines)
        
        for imp, count in import_counts.items():
            if count >= 2:
                pattern_id += 1
                patterns[f"@IMP{pattern_id:04d}"] = imp
        
        # 4. Find ALL repeated class definitions
        class_pattern = r'(class\s+\w+[^:]*:[^\n]*(?:\n(?:    |\t)[^\n]+)*)'
        classes = re.findall(class_pattern, content)
        class_counts = Counter(classes)
        
        for cls, count in class_counts.items():
            if count >= 2:
                pattern_id += 1
                patterns[f"@CLS{pattern_id:04d}"] = cls
        
        # 5. Find repeated 2-line blocks
        for i in range(len(lines) - 1):
            block = '\n'.join(lines[i:i+2])
            if len(block) >= 20 and content.count(block) >= 2:
                pattern_id += 1
                patterns[f"@BLK2_{pattern_id:04d}"] = block
                if pattern_id >= 100:  # Limit to prevent too many
                    break
        
        # 6. Find repeated 3-line blocks
        for i in range(len(lines) - 2):
            block = '\n'.join(lines[i:i+3])
            if len(block) >= 30 and content.count(block) >= 2:
                pattern_id += 1
                patterns[f"@BLK3_{pattern_id:04d}"] = block
                if pattern_id >= 150:
                    break
        
        # 7. Find repeated expressions
        expressions = re.findall(r'(\w+\s*=\s*[^\n]+)', content)
        expr_counts = Counter(expressions)
        
        for expr, count in expr_counts.items():
            if count >= 3 and len(expr) >= 10:
                pattern_id += 1
                patterns[f"@EXPR{pattern_id:04d}"] = expr
        
        # 8. Find repeated if statements
        if_pattern = r'(if\s+[^:]+:[^\n]*(?:\n(?:    |\t)[^\n]+)*)'
        ifs = re.findall(if_pattern, content)
        if_counts = Counter(ifs)
        
        for if_stmt, count in if_counts.items():
            if count >= 2:
                pattern_id += 1
                patterns[f"@IF{pattern_id:04d}"] = if_stmt
        
        # 9. Find repeated for loops
        for_pattern = r'(for\s+\w+\s+in\s+[^:]+:[^\n]*(?:\n(?:    |\t)[^\n]+)*)'
        for_loops = re.findall(for_pattern, content)
        for_counts = Counter(for_loops)
        
        for loop, count in for_counts.items():
            if count >= 2:
                pattern_id += 1
                patterns[f"@FOR{pattern_id:04d}"] = loop
        
        # 10. Find repeated try-except blocks
        try_pattern = r'(try:[^\n]*(?:\n(?:    |\t)[^\n]+)*\nexcept[^:]*:[^\n]*(?:\n(?:    |\t)[^\n]+)*)'
        try_blocks = re.findall(try_pattern, content)
        try_counts = Counter(try_blocks)
        
        for try_block, count in try_counts.items():
            if count >= 2:
                pattern_id += 1
                patterns[f"@TRY{pattern_id:04d}"] = try_block
        
        print(f"✅ Extracted {len(patterns)} patterns total:")
        
        # Count by type
        types = {}
        for key in patterns:
            ptype = key.split('_')[0].replace('@', '').replace('0', '').replace('1', '').replace('2', '').replace('3', '').replace('4', '')
            types[ptype] = types.get(ptype, 0) + 1
        
        for ptype, count in sorted(types.items()):
            print(f"   {ptype}: {count} patterns")
        
        return patterns
    
    def compress_with_patterns(self, content: str, patterns: Dict[str, str]) -> Tuple[str, float]:
        """
        Apply patterns to compress content
        """
        compressed = content
        
        # Sort patterns by length (longest first for best compression)
        sorted_patterns = sorted(patterns.items(), key=lambda x: len(x[1]), reverse=True)
        
        for pattern_id, pattern_text in sorted_patterns:
            if pattern_text in compressed:
                compressed = compressed.replace(pattern_text, pattern_id)
        
        ratio = len(content) / len(compressed) if compressed else 1.0
        return compressed, ratio


# Test the fixed extractor
if __name__ == "__main__":
    extractor = FixedPatternExtractor()
    
    # Test with repetitive code
    test_code = """
import os
import sys
from typing import List, Dict

def process_data(data):
    result = []
    for item in data:
        result.append(item * 2)
    return result

def process_data(data):
    result = []
    for item in data:
        result.append(item * 2)
    return result

class DataProcessor:
    def __init__(self):
        self.data = []
    
    def process(self):
        return process_data(self.data)

class DataProcessor:
    def __init__(self):
        self.data = []
    
    def process(self):
        return process_data(self.data)

import os
import sys
from typing import List, Dict

for i in range(10):
    print(i)

for i in range(10):
    print(i)

if x > 0:
    print("positive")

if x > 0:
    print("positive")
""" * 2  # Double it for more patterns

    print("FIXED PATTERN EXTRACTION TEST")
    print("=" * 60)
    print(f"Original size: {len(test_code)} bytes")
    
    patterns = extractor.extract_all_patterns(test_code)
    
    compressed, ratio = extractor.compress_with_patterns(test_code, patterns)
    
    print(f"\n📊 Compression Results:")
    print(f"   Compressed size: {len(compressed)} bytes")
    print(f"   Compression ratio: {ratio:.2f}x")
    print(f"   Size reduction: {(1 - 1/ratio) * 100:.1f}%")
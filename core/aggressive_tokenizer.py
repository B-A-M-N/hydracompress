#!/usr/bin/env python3
"""
Aggressive Tokenization Compression
Break content into tokens and replace common tokens with short codes
"""

import re
from typing import Dict, Tuple, List
from collections import Counter

class AggressiveTokenizer:
    """
    Tokenize and compress aggressively
    """
    
    def __init__(self):
        self.MIN_TOKEN_LENGTH = 3  # Even tiny tokens
        self.MIN_TOKEN_FREQ = 2    # Just 2 occurrences
        
    def compress(self, content: str) -> Tuple[str, Dict[str, str], float]:
        """
        Aggressive tokenization compression
        """
        # Step 1: Tokenize EVERYTHING
        tokens = self.tokenize(content)
        
        # Step 2: Count token frequencies
        token_counts = Counter(tokens)
        
        # Step 3: Build compression dictionary
        # Sort by frequency * length (biggest savings first)
        token_savings = [
            (token, count, count * (len(token) - 2))  # -2 for the replacement
            for token, count in token_counts.items()
            if count >= self.MIN_TOKEN_FREQ and len(token) >= self.MIN_TOKEN_LENGTH
        ]
        token_savings.sort(key=lambda x: x[2], reverse=True)
        
        # Step 4: Create replacements
        compressed = content
        replacements = {}
        
        # Use single characters first, then double
        replacement_chars = list("☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼")
        replacement_chars += [f"α{i}" for i in range(100)]
        replacement_chars += [f"β{i}" for i in range(100)]
        replacement_chars += [f"γ{i}" for i in range(100)]
        
        for i, (token, count, savings) in enumerate(token_savings[:len(replacement_chars)]):
            if savings > 0:  # Only if it actually saves space
                replacement = replacement_chars[i]
                replacements[replacement] = token
                # Use word boundaries for safety
                compressed = re.sub(r'\b' + re.escape(token) + r'\b', replacement, compressed)
        
        # Calculate ratio
        original_size = len(content)
        compressed_size = len(compressed)
        ratio = original_size / compressed_size if compressed_size > 0 else 1.0
        
        print(f"🔥 Aggressive tokenization:")
        print(f"   Original: {original_size} bytes")
        print(f"   Compressed: {compressed_size} bytes")
        print(f"   Ratio: {ratio:.2f}x")
        print(f"   Tokens replaced: {len(replacements)}")
        
        return compressed, replacements, ratio
    
    def tokenize(self, content: str) -> List[str]:
        """
        Tokenize content into all meaningful units
        """
        # Split on word boundaries and symbols
        tokens = re.findall(r'\b\w+\b|[^\w\s]', content)
        
        # Also extract common programming patterns
        patterns = []
        
        # Variable assignments
        patterns.extend(re.findall(r'\w+\s*=\s*\w+', content))
        
        # Function calls
        patterns.extend(re.findall(r'\w+\([^)]*\)', content))
        
        # Common Python keywords with context
        patterns.extend(re.findall(r'def\s+\w+', content))
        patterns.extend(re.findall(r'class\s+\w+', content))
        patterns.extend(re.findall(r'import\s+\w+', content))
        patterns.extend(re.findall(r'from\s+\w+', content))
        patterns.extend(re.findall(r'if\s+\w+', content))
        patterns.extend(re.findall(r'for\s+\w+\s+in', content))
        
        # Common code blocks
        patterns.extend(re.findall(r'try:\s*\n\s*except', content))
        patterns.extend(re.findall(r'if\s+__name__\s*==\s*["\']__main__["\']', content))
        
        return tokens + patterns
    
    def decompress(self, compressed: str, replacements: Dict[str, str]) -> str:
        """
        Decompress by restoring tokens
        """
        decompressed = compressed
        for replacement, token in replacements.items():
            decompressed = decompressed.replace(replacement, token)
        return decompressed


class HybridCompressor:
    """
    Combine multiple compression techniques
    """
    
    def __init__(self):
        from core.fix_pattern_extraction import FixedPatternExtractor
        self.pattern_extractor = FixedPatternExtractor()
        self.tokenizer = AggressiveTokenizer()
        
    def compress(self, content: str) -> Tuple[str, Dict, float]:
        """
        Apply multiple compression techniques
        """
        print("\n🚀 HYBRID COMPRESSION")
        print("=" * 60)
        
        original_size = len(content)
        
        # Stage 1: Pattern extraction
        patterns = self.pattern_extractor.extract_all_patterns(content)
        if patterns:
            stage1, ratio1 = self.pattern_extractor.compress_with_patterns(content, patterns)
            print(f"Stage 1 (Patterns): {ratio1:.2f}x")
        else:
            stage1 = content
            ratio1 = 1.0
        
        # Stage 2: Aggressive tokenization on the compressed result
        stage2, tokens, ratio2 = self.tokenizer.compress(stage1)
        
        # Total compression
        final_size = len(stage2)
        total_ratio = original_size / final_size if final_size > 0 else 1.0
        
        print(f"\n📊 FINAL RESULTS:")
        print(f"   Original: {original_size} bytes")
        print(f"   Final: {final_size} bytes")
        print(f"   Total ratio: {total_ratio:.2f}x")
        
        return stage2, {'patterns': patterns, 'tokens': tokens}, total_ratio


# Test it
if __name__ == "__main__":
    # Test with Python code that has some repetition
    test_code = """
import os
import sys
from typing import Dict, List

def process_data(data: Dict) -> List:
    result = []
    for item in data:
        if item:
            result.append(item)
    return result

def analyze_data(data: Dict) -> List:
    result = []
    for item in data:
        if item:
            result.append(item * 2)
    return result

class DataProcessor:
    def __init__(self):
        self.data = []
        
    def process(self, data: Dict) -> List:
        result = []
        for item in data:
            result.append(item)
        return result
"""
    
    print("AGGRESSIVE COMPRESSION TEST")
    print("=" * 60)
    
    # Test tokenizer
    tokenizer = AggressiveTokenizer()
    compressed, tokens, ratio = tokenizer.compress(test_code)
    
    print(f"\nCompressed content preview:")
    print(compressed[:200] + "...")
    
    # Test hybrid
    print("\n" + "=" * 60)
    hybrid = HybridCompressor()
    final, all_replacements, total_ratio = hybrid.compress(test_code)
    
    print(f"\n✅ Achieved {total_ratio:.2f}x compression!")
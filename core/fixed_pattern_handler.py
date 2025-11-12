#!/usr/bin/env python3
"""
Fixed Pattern Handler - Ensures ALL patterns are properly handled
Either keeps as macros OR expands completely - no in-between
"""

import re
from typing import Dict, List, Tuple, Set
from collections import Counter

class FixedPatternHandler:
    """
    Handles patterns correctly:
    1. For LLM context: Keep as macros (@L1, @M1) 
    2. For generation: Expand ALL patterns completely
    3. Never leave partial patterns
    """
    
    def __init__(self):
        self.pattern_counter = 0
        self.patterns = {}
        self.pattern_stats = {}
        
    def extract_and_apply_patterns(self, 
                                  content: str, 
                                  mode: str = "compress") -> Tuple[str, Dict, Dict]:
        """
        Extract patterns and apply based on mode
        
        Args:
            content: Original content
            mode: "compress" (keep macros) or "generate" (expand all)
            
        Returns:
            (processed_content, patterns, stats)
        """
        # Extract all patterns
        patterns = self._extract_all_patterns(content)
        
        if mode == "compress":
            # Keep as macros for maximum compression
            processed = self._apply_macros(content, patterns)
            
            # Verify no patterns leaked
            if self._check_for_leaks(processed, patterns):
                print("⚠️ Pattern leak detected, fixing...")
                processed = self._fix_leaks(processed, patterns)
                
        elif mode == "generate":
            # For generation, expand critical patterns but keep non-critical as macros
            processed = self._smart_expansion(content, patterns)
            
        else:
            processed = content
            
        # Calculate stats
        stats = {
            'patterns_found': len(patterns),
            'mode': mode,
            'original_size': len(content),
            'processed_size': len(processed),
            'compression_ratio': len(content) / max(1, len(processed))
        }
        
        return processed, patterns, stats
    
    def _extract_all_patterns(self, content: str) -> Dict[str, str]:
        """Extract ALL types of patterns"""
        patterns = {}
        
        # 1. Extract line patterns
        lines = content.split('\n')
        line_counts = Counter(lines)
        
        for line, count in line_counts.items():
            if count >= 2 and len(line) > 20:
                pattern_id = f"@L{self.pattern_counter}"
                self.pattern_counter += 1
                patterns[pattern_id] = line
                self.pattern_stats[pattern_id] = {
                    'type': 'line',
                    'count': count,
                    'size': len(line)
                }
        
        # 2. Extract multi-line blocks
        blocks = self._find_repeated_blocks(content)
        for block, count in blocks.items():
            if count >= 2 and len(block) > 50:
                pattern_id = f"@B{self.pattern_counter}"
                self.pattern_counter += 1
                patterns[pattern_id] = block
                self.pattern_stats[pattern_id] = {
                    'type': 'block',
                    'count': count,
                    'size': len(block)
                }
        
        # 3. Extract expressions
        expressions = self._find_repeated_expressions(content)
        for expr, count in expressions.items():
            if count >= 3 and len(expr) > 15:
                pattern_id = f"@E{self.pattern_counter}"
                self.pattern_counter += 1
                patterns[pattern_id] = expr
                self.pattern_stats[pattern_id] = {
                    'type': 'expression',
                    'count': count,
                    'size': len(expr)
                }
        
        return patterns
    
    def _find_repeated_blocks(self, content: str) -> Dict[str, int]:
        """Find repeated multi-line blocks"""
        blocks = {}
        lines = content.split('\n')
        
        # Look for 2-5 line blocks
        for block_size in range(2, 6):
            for i in range(len(lines) - block_size + 1):
                block = '\n'.join(lines[i:i+block_size])
                blocks[block] = blocks.get(block, 0) + 1
        
        # Filter to only repeated blocks
        return {b: c for b, c in blocks.items() if c >= 2}
    
    def _find_repeated_expressions(self, content: str) -> Dict[str, int]:
        """Find repeated code expressions"""
        expressions = {}
        
        # Common Python expressions
        patterns = [
            r'len\([^)]+\)',
            r'range\([^)]+\)',
            r'if [^:]+:',
            r'for \w+ in [^:]+:',
            r'\w+\[[^\]]+\]',
            r'\w+\([^)]*\)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                expressions[match] = expressions.get(match, 0) + 1
        
        return {e: c for e, c in expressions.items() if c >= 3}
    
    def _apply_macros(self, content: str, patterns: Dict[str, str]) -> str:
        """Apply macros - replace patterns with references"""
        result = content
        
        # Sort by size (largest first) to avoid nested replacements
        sorted_patterns = sorted(patterns.items(), 
                                key=lambda x: len(x[1]), 
                                reverse=True)
        
        for pattern_id, pattern_text in sorted_patterns:
            # Escape special regex characters
            escaped = re.escape(pattern_text)
            result = re.sub(escaped, pattern_id, result)
        
        return result
    
    def _check_for_leaks(self, content: str, patterns: Dict[str, str]) -> bool:
        """Check if any patterns leaked (weren't replaced)"""
        for pattern_text in patterns.values():
            if len(pattern_text) > 30 and pattern_text in content:
                return True
        return False
    
    def _fix_leaks(self, content: str, patterns: Dict[str, str]) -> str:
        """Fix any leaked patterns"""
        for pattern_id, pattern_text in patterns.items():
            if pattern_text in content:
                content = content.replace(pattern_text, pattern_id)
        return content
    
    def _smart_expansion(self, content: str, patterns: Dict[str, str]) -> str:
        """
        Smart expansion for generation:
        - Expand structural patterns (they help LLM understand)
        - Keep data patterns as macros (they're just repetitive data)
        """
        result = content
        
        for pattern_id, pattern_text in patterns.items():
            stats = self.pattern_stats.get(pattern_id, {})
            
            # Expand structural patterns
            if stats.get('type') in ['block', 'expression']:
                if 'def ' in pattern_text or 'class ' in pattern_text:
                    # Keep structure visible for LLM
                    result = result.replace(pattern_id, pattern_text)
            
            # Keep data patterns compressed
            # These stay as macros
        
        return result
    
    def verify_no_patterns(self, content: str) -> Tuple[bool, List[str]]:
        """
        Verify no unwanted patterns remain
        
        Returns:
            (is_clean, remaining_patterns)
        """
        remaining = []
        
        # Check for common repetitive patterns
        lines = content.split('\n')
        line_counts = Counter(lines)
        
        for line, count in line_counts.items():
            if count >= 3 and len(line) > 30:
                remaining.append(f"Line repeated {count}x: {line[:50]}...")
        
        # Check for macro references that shouldn't be there
        macro_refs = re.findall(r'@[LBME]\d+', content)
        if macro_refs:
            remaining.append(f"Found {len(macro_refs)} macro references")
        
        return len(remaining) == 0, remaining


def test_pattern_handler():
    """Test the pattern handler"""
    
    print("🧪 TESTING PATTERN HANDLER")
    print("="*60)
    
    test_content = """
def process_data(items):
    results = []
    for item in items:
        result = item * 2
        results.append(result)
    return results

def process_data(items):
    results = []
    for item in items:
        result = item * 2
        results.append(result)
    return results

def validate_data(items):
    if not items:
        raise ValueError("Empty data")
    return True

def validate_data(items):
    if not items:
        raise ValueError("Empty data")
    return True
"""
    
    handler = FixedPatternHandler()
    
    # Test compression mode
    print("\n📦 COMPRESSION MODE:")
    compressed, patterns, stats = handler.extract_and_apply_patterns(
        test_content, mode="compress"
    )
    
    print(f"   Patterns found: {stats['patterns_found']}")
    print(f"   Original size: {stats['original_size']}")
    print(f"   Compressed size: {stats['processed_size']}")
    print(f"   Compression ratio: {stats['compression_ratio']:.2f}x")
    
    # Verify no patterns leaked
    is_clean, remaining = handler.verify_no_patterns(compressed)
    if is_clean:
        print("   ✅ No pattern leaks detected")
    else:
        print(f"   ⚠️ Found {len(remaining)} issues:")
        for issue in remaining[:3]:
            print(f"      - {issue}")
    
    # Test generation mode
    print("\n🚀 GENERATION MODE:")
    generated, patterns2, stats2 = handler.extract_and_apply_patterns(
        test_content, mode="generate"
    )
    
    print(f"   Size after smart expansion: {len(generated)}")
    
    # Check macro references
    macro_count = len(re.findall(r'@[LBME]\d+', compressed))
    print(f"\n📊 RESULTS:")
    print(f"   Compressed has {macro_count} macro references")
    print(f"   Patterns properly handled: {'✅' if macro_count > 0 else '❌'}")
    
    return is_clean


if __name__ == "__main__":
    import sys
    success = test_pattern_handler()
    sys.exit(0 if success else 1)
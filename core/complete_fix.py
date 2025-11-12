#!/usr/bin/env python3
"""
COMPLETE FIX - Addresses all critical issues:
1. Pattern expansion that ACTUALLY works
2. Single consistent token calculation
3. No compression cap for generation
4. Aggressive meta-sampling (10%/3%/1%)
"""

import re
import ast
from typing import Dict, List, Tuple, Optional
from collections import Counter
from pathlib import Path

class CompleteFixCompressor:
    """
    Complete fix for all compression issues
    """
    
    def __init__(self):
        # Single source of truth for tokens
        self.CHARS_PER_TOKEN = 4
        
        # Aggressive meta-sampling rates
        self.PRESERVATION_RATES = {
            'critical': 0.10,    # 10% - signatures + unique logic only
            'supporting': 0.03,  # 3% - just class/method names
            'reference': 0.01    # 1% - just filename
        }
        
        # NO compression cap for generation
        self.MAX_COMPRESSION = None  # Unlimited
        
        # Pattern tracking
        self.pattern_dict = {}
        self.pattern_counter = 0
        
    def compress_for_llm(self, 
                         files: Dict[str, str],
                         target_tokens: int = 31500,
                         task: str = 'generate') -> Dict:
        """
        Complete compression pipeline with WORKING pattern expansion
        """
        print(f"\n🚀 COMPLETE FIX COMPRESSION FOR {task.upper()}")
        print("="*60)
        
        # Calculate original size
        original_chars = sum(len(c) for c in files.values())
        original_tokens = self._calculate_tokens(original_chars)
        
        print(f"📊 Original: {original_chars:,} chars ({original_tokens:,} tokens)")
        print(f"🎯 Target: {target_tokens:,} tokens")
        
        # Step 1: Categorize files
        categorized = self._categorize_files(files)
        
        # Step 2: Apply aggressive meta-sampling
        sampled_content = self._apply_meta_sampling(categorized)
        
        # Step 3: Extract patterns
        patterns = self._extract_all_patterns(sampled_content)
        
        # Step 4: Apply patterns (create compressed version)
        compressed = self._apply_patterns(sampled_content, patterns)
        
        # Step 5: Check if more compression needed
        compressed_tokens = self._calculate_tokens(len(compressed))
        
        if compressed_tokens > target_tokens:
            print(f"\n⚠️ Need more compression: {compressed_tokens} > {target_tokens}")
            compressed = self._apply_extreme_compression(compressed, target_tokens)
        
        # Step 6: CRITICAL - Expand ALL patterns for LLM
        final_content = self._expand_all_patterns(compressed, patterns)
        
        # Step 7: Verify NO patterns remain
        self._verify_no_patterns(final_content)
        
        # Step 8: Final token calculation (SINGLE SOURCE)
        final_tokens = self._calculate_tokens(len(final_content))
        
        # Display results
        print(f"\n✅ FINAL RESULTS:")
        print(f"   Original: {original_chars:,} chars")
        print(f"   Final: {len(final_content):,} chars")
        print(f"   Compression: {original_chars/max(1, len(final_content)):.1f}x")
        print(f"   Tokens: {final_tokens:,} (target: {target_tokens:,})")
        print(f"   Fits: {'✅ YES' if final_tokens <= target_tokens else '❌ NO'}")
        print(f"   Patterns expanded: {len(patterns)}")
        
        return {
            'content': final_content,  # FULLY EXPANDED
            'tokens': final_tokens,    # CONSISTENT CALCULATION
            'size': len(final_content),
            'compression_ratio': original_chars / max(1, len(final_content)),
            'within_budget': final_tokens <= target_tokens,
            'patterns_used': len(patterns),
            'method': 'complete_fix'
        }
    
    def _calculate_tokens(self, char_count: int) -> int:
        """Single source of truth for token calculation"""
        return char_count // self.CHARS_PER_TOKEN
    
    def _categorize_files(self, files: Dict[str, str]) -> Dict[str, List]:
        """Categorize files by importance"""
        critical = []
        supporting = []
        reference = []
        
        for filename, content in files.items():
            # Score based on various factors
            score = 0
            
            # Filename indicators
            if any(kw in filename.lower() for kw in ['test', 'main', 'app', 'core']):
                score += 5
            if any(kw in filename.lower() for kw in ['api', 'handler', 'service']):
                score += 3
            if any(kw in filename.lower() for kw in ['util', 'helper', 'config']):
                score += 1
            
            # Content indicators
            if '__main__' in content:
                score += 5
            if 'class ' in content:
                score += 2
            if 'def ' in content:
                score += 1
            
            # Categorize based on score
            if score >= 5:
                critical.append((filename, content))
            elif score >= 2:
                supporting.append((filename, content))
            else:
                reference.append((filename, content))
        
        print(f"\n📂 File Categories:")
        print(f"   Critical: {len(critical)} files")
        print(f"   Supporting: {len(supporting)} files")
        print(f"   Reference: {len(reference)} files")
        
        return {
            'critical': critical,
            'supporting': supporting,
            'reference': reference
        }
    
    def _apply_meta_sampling(self, categorized: Dict) -> str:
        """Apply aggressive meta-sampling"""
        sampled_parts = []
        
        print(f"\n🎯 Aggressive Meta-Sampling:")
        
        # Critical files - 10% preservation
        for filename, content in categorized['critical']:
            sampled = self._sample_critical(content)
            sampled_parts.append(f"# {filename} (critical)\n{sampled}")
            ratio = len(content) / max(1, len(sampled))
            print(f"   {filename}: {len(content)} → {len(sampled)} ({ratio:.1f}x)")
        
        # Supporting files - 3% preservation  
        for filename, content in categorized['supporting']:
            sampled = self._sample_supporting(content)
            sampled_parts.append(f"# {filename} (supporting)\n{sampled}")
        
        # Reference files - 1% preservation
        for filename, content in categorized['reference']:
            sampled = f"# {filename} (reference - {len(content)} chars)"
            sampled_parts.append(sampled)
        
        return '\n\n'.join(sampled_parts)
    
    def _sample_critical(self, content: str) -> str:
        """Sample critical files - 10% preservation"""
        lines = content.split('\n')
        preserved = []
        
        # Always keep imports
        for line in lines:
            if line.strip().startswith(('import ', 'from ')):
                preserved.append(line)
        
        # Keep class and function signatures
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    preserved.append(f"class {node.name}:")
                elif isinstance(node, ast.FunctionDef):
                    args = ', '.join(a.arg for a in node.args.args)
                    preserved.append(f"def {node.name}({args}):")
        except:
            # Fallback for non-Python
            for line in lines:
                if any(kw in line for kw in ['class ', 'def ', 'function ', 'const ']):
                    preserved.append(line.strip())
        
        # Limit to 10% of original
        max_lines = max(1, len(lines) // 10)
        return '\n'.join(preserved[:max_lines])
    
    def _sample_supporting(self, content: str) -> str:
        """Sample supporting files - 3% preservation"""
        lines = content.split('\n')
        preserved = []
        
        # Just class and function names
        for line in lines:
            if 'class ' in line:
                preserved.append(line.split('class ')[1].split('(')[0].split(':')[0])
            elif 'def ' in line:
                preserved.append(line.split('def ')[1].split('(')[0])
        
        # Limit to 3% of original
        max_items = max(1, len(lines) * 3 // 100)
        return '\n'.join(preserved[:max_items])
    
    def _extract_all_patterns(self, content: str) -> Dict[str, str]:
        """Extract ALL patterns for compression"""
        patterns = {}
        
        # Line patterns
        lines = content.split('\n')
        line_counts = Counter(lines)
        
        for line, count in line_counts.items():
            if count >= 2 and len(line) > 15:
                self.pattern_counter += 1
                pattern_id = f"@L{self.pattern_counter}"
                patterns[pattern_id] = line
        
        # String patterns
        strings = re.findall(r'"[^"]{10,}"', content)
        string_counts = Counter(strings)
        
        for string, count in string_counts.items():
            if count >= 2:
                self.pattern_counter += 1
                pattern_id = f"@S{self.pattern_counter}"
                patterns[pattern_id] = string
        
        print(f"\n🔍 Pattern Extraction:")
        print(f"   Found {len(patterns)} patterns")
        print(f"   Potential savings: {sum(len(p) * (line_counts.get(p, 2) - 1) for p in patterns.values())} chars")
        
        return patterns
    
    def _apply_patterns(self, content: str, patterns: Dict[str, str]) -> str:
        """Apply patterns to create compressed version"""
        compressed = content
        
        # Sort by length to avoid nested replacements
        sorted_patterns = sorted(patterns.items(), 
                                key=lambda x: len(x[1]), 
                                reverse=True)
        
        for pattern_id, pattern_text in sorted_patterns:
            compressed = compressed.replace(pattern_text, pattern_id)
        
        return compressed
    
    def _apply_extreme_compression(self, content: str, target_tokens: int) -> str:
        """Apply extreme compression if needed"""
        current_tokens = self._calculate_tokens(len(content))
        
        if current_tokens <= target_tokens:
            return content
        
        # Calculate how much to keep
        keep_ratio = target_tokens / current_tokens
        target_chars = int(len(content) * keep_ratio * 0.9)  # 90% to be safe
        
        print(f"   Applying extreme compression: keeping {keep_ratio:.1%}")
        
        # Smart truncation - keep important parts
        lines = content.split('\n')
        important_lines = []
        other_lines = []
        
        for line in lines:
            if any(kw in line for kw in ['class ', 'def ', 'import ', '@']):
                important_lines.append(line)
            else:
                other_lines.append(line)
        
        # Build result prioritizing important lines
        result = '\n'.join(important_lines)
        
        # Add other lines until we hit limit
        for line in other_lines:
            if len(result) + len(line) < target_chars:
                result += '\n' + line
            else:
                break
        
        return result + "\n# [Truncated for context]"
    
    def _expand_all_patterns(self, content: str, patterns: Dict[str, str]) -> str:
        """ACTUALLY expand ALL patterns - verified"""
        if not patterns:
            return content
        
        print(f"\n🔧 EXPANDING ALL PATTERNS:")
        
        expanded = content
        total_expansions = 0
        
        # Expand in order of pattern ID to avoid issues
        for pattern_id in sorted(patterns.keys()):
            pattern_text = patterns[pattern_id]
            count = expanded.count(pattern_id)
            
            if count > 0:
                expanded = expanded.replace(pattern_id, pattern_text)
                total_expansions += count
                print(f"   ✅ Expanded {pattern_id}: {count} occurrences")
        
        print(f"   Total: {total_expansions} expansions")
        
        # CRITICAL: Verify NO patterns remain
        remaining = re.findall(r'@[A-Z]\d+', expanded)
        if remaining:
            print(f"   ❌ WARNING: {len(remaining)} patterns still found!")
            print(f"      Remaining: {remaining[:5]}")
            
            # Force expand any remaining
            for pattern in remaining:
                if pattern in patterns:
                    expanded = expanded.replace(pattern, patterns[pattern])
                    print(f"   🔧 Force-expanded {pattern}")
        
        return expanded
    
    def _verify_no_patterns(self, content: str):
        """Verify absolutely NO patterns remain"""
        patterns = re.findall(r'@[A-Z]\d+', content)
        
        if patterns:
            print(f"\n❌ CRITICAL ERROR: {len(patterns)} patterns still in output!")
            print(f"   Found: {patterns[:10]}")
            raise Exception("PATTERNS NOT EXPANDED! LLM will fail!")
        else:
            print(f"\n✅ VERIFIED: No patterns in output")


def test_complete_fix():
    """Test the complete fix"""
    
    print("🧪 TESTING COMPLETE FIX")
    print("="*60)
    
    # Create realistic test files
    test_files = {}
    
    # Add many files to simulate real scenario
    for i in range(82):  # Same as original problem
        if i < 25:  # Critical files
            test_files[f"critical_{i}.py"] = f"""
import os
import sys

class Critical{i}:
    def __init__(self):
        self.data = []
    
    def process(self, items):
        results = []
        for item in items:
            results.append(item * 2)
        return results
    
    def validate(self):
        if not self.data:
            raise ValueError("Empty data")
        return True
""" * 10  # Make them larger
        else:  # Supporting/reference files
            test_files[f"support_{i}.py"] = "def helper(): pass\n" * 50
    
    # Test compression
    compressor = CompleteFixCompressor()
    result = compressor.compress_for_llm(test_files, target_tokens=31500)
    
    print("\n"+"="*60)
    print("🏆 TEST RESULTS:")
    print(f"   Final tokens: {result['tokens']:,}")
    print(f"   Within budget (31.5K): {result['within_budget']}")
    print(f"   Compression ratio: {result['compression_ratio']:.1f}x")
    
    # CRITICAL: Check for patterns
    if '@L' in result['content'] or '@S' in result['content'] or '@E' in result['content']:
        print("   ❌ FAILED: Patterns found in output!")
        return False
    else:
        print("   ✅ SUCCESS: No patterns in output!")
        
    # Verify token calculation consistency
    manual_tokens = len(result['content']) // 4
    if manual_tokens == result['tokens']:
        print(f"   ✅ Token calculation consistent: {result['tokens']}")
    else:
        print(f"   ❌ Token mismatch: {result['tokens']} vs {manual_tokens}")
        
    return result['within_budget'] and '@' not in result['content']


if __name__ == "__main__":
    import sys
    success = test_complete_fix()
    sys.exit(0 if success else 1)
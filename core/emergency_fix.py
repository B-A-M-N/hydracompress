#!/usr/bin/env python3
"""
EMERGENCY FIX - Actually expand patterns and fix token calculation
"""

import re
from typing import Dict, Tuple, Optional
from pathlib import Path

class EmergencyPatternExpander:
    """
    ACTUALLY expands patterns - not just claims to
    """
    
    def __init__(self):
        self.chars_per_token = 4  # Single source of truth
        
    def expand_all_patterns(self, content: str, pattern_dict: Dict[str, str]) -> str:
        """
        ACTUALLY expand ALL patterns - verify none remain
        """
        expanded = content
        
        # Sort patterns by length (longest first) to avoid nested issues
        sorted_patterns = sorted(pattern_dict.items(), 
                                key=lambda x: len(x[1]), 
                                reverse=True)
        
        # Track what we're expanding
        expansion_count = 0
        
        for pattern_id, pattern_text in sorted_patterns:
            # Count occurrences before
            count_before = expanded.count(pattern_id)
            
            if count_before > 0:
                # ACTUALLY REPLACE
                expanded = expanded.replace(pattern_id, pattern_text)
                expansion_count += count_before
                print(f"   ✅ Expanded {pattern_id} ({count_before} occurrences)")
        
        # VERIFY no patterns remain
        remaining_patterns = re.findall(r'@[A-Z]\d+', expanded)
        if remaining_patterns:
            print(f"   ❌ WARNING: {len(remaining_patterns)} patterns STILL in output!")
            print(f"      Remaining: {remaining_patterns[:10]}")
            
            # FORCE expansion of remaining patterns
            for pattern in remaining_patterns:
                if pattern in pattern_dict:
                    expanded = expanded.replace(pattern, pattern_dict[pattern])
                    print(f"   🔧 Force-expanded {pattern}")
        
        # Final verification
        final_check = re.findall(r'@[A-Z]\d+', expanded)
        if final_check:
            raise Exception(f"CRITICAL: {len(final_check)} patterns STILL remain after expansion!")
        
        print(f"   ✅ All {expansion_count} patterns expanded successfully")
        return expanded
    
    def calculate_tokens(self, content: str) -> int:
        """
        Single source of truth for token calculation
        """
        return len(content) // self.chars_per_token
    
    def verify_no_patterns(self, content: str) -> bool:
        """
        Verify absolutely no patterns remain
        """
        patterns = re.findall(r'@[A-Z]\d+', content)
        if patterns:
            print(f"❌ FOUND {len(patterns)} patterns: {patterns[:5]}")
            return False
        return True


class AggressiveMetaSampler:
    """
    More aggressive meta-sampling for generation
    """
    
    def __init__(self):
        self.preservation_rates = {
            'critical': 0.35,    # 35% - signatures + implementations
            'supporting': 0.20,  # 20% - structure + some logic
            'reference': 0.10    # 10% - outline + key methods
        }
    
    def sample_content(self, content: str, file_type: str) -> str:
        """
        Sample content based on type - ensuring minimum preservation
        """
        rate = self.preservation_rates.get(file_type, 0.05)
        
        if rate >= 1.0:
            return content
        
        lines = content.split('\n')
        target_lines = max(10, int(len(lines) * rate))  # At least 10 lines
        
        if file_type == 'critical':
            # Keep signatures and key logic (30% preservation)
            preserved = []
            # First pass: get all important lines
            for line in lines:
                if any(kw in line for kw in ['def ', 'class ', 'import ', 'from ']):
                    preserved.append(line)
            
            # Second pass: add body lines to reach target
            for line in lines:
                if len(preserved) >= target_lines:
                    break
                if line not in preserved and line.strip():
                    if any(kw in line for kw in ['return', 'raise', '=', 'if', 'for', 'while']):
                        preserved.append(line)
            
            # Third pass: add any remaining lines to reach minimum
            for line in lines:
                if len(preserved) >= target_lines:
                    break
                if line not in preserved:
                    preserved.append(line)
            
            return '\n'.join(preserved[:target_lines])
            
        elif file_type == 'supporting':
            # Class and function names with some structure (15% preservation)
            preserved = []
            target_lines = max(5, int(len(lines) * rate))
            
            for line in lines:
                if 'class ' in line or 'def ' in line:
                    preserved.append(line)
                if len(preserved) >= target_lines:
                    break
            
            # Add more lines if needed
            for line in lines:
                if len(preserved) >= target_lines:
                    break
                if line.strip() and line not in preserved:
                    preserved.append(line)
            
            return '\n'.join(preserved[:target_lines])
            
        else:  # reference
            # Filename + outline (5% preservation)
            target_lines = max(3, int(len(lines) * rate))
            preserved = [f"# File: reference"]
            
            # Add some structure
            for line in lines[:target_lines-1]:
                if line.strip():
                    preserved.append(line)
            
            return '\n'.join(preserved[:target_lines])


class FixedCompressionPipeline:
    """
    Fixed pipeline that ACTUALLY works
    """
    
    def __init__(self, max_compression: Optional[float] = 30.0):
        self.max_compression = max_compression  # Default 30x max (was None)
        self.expander = EmergencyPatternExpander()
        self.sampler = AggressiveMetaSampler()
        self.min_chars_per_file = 300  # Minimum 300 chars per file
        
    def compress_for_generation(self, 
                               files: Dict[str, str], 
                               target_tokens: int = 31500,
                               task_type: str = 'generate') -> Dict:
        """
        Compress files for generation with WORKING pattern expansion
        """
        print("\n🚀 EMERGENCY FIX: Compression Pipeline")
        print("="*60)
        print(f"Task type: {task_type}")
        
        # For generation, we MUST expand patterns
        expand_patterns = (task_type == 'generate')
        
        # Step 1: Aggressive meta-sampling
        print("\n📊 Aggressive Meta-Sampling:")
        sampled_files = {}
        
        for filename, content in files.items():
            # Determine file type
            if 'test' in filename.lower() or 'main' in filename.lower():
                file_type = 'critical'
            elif 'util' in filename.lower() or 'helper' in filename.lower():
                file_type = 'supporting'
            else:
                file_type = 'reference'
            
            sampled = self.sampler.sample_content(content, file_type)
            sampled_files[filename] = sampled
            
            original_size = len(content)
            sampled_size = len(sampled)
            ratio = original_size / max(1, sampled_size)
            print(f"   {filename}: {original_size} → {sampled_size} ({ratio:.1f}x)")
        
        # Step 2: Extract patterns
        print("\n🔍 Pattern Extraction:")
        all_content = '\n'.join(sampled_files.values())
        patterns = self._extract_patterns(all_content)
        print(f"   Found {len(patterns)} patterns")
        
        # Step 3: Apply patterns
        compressed = all_content
        for pattern_id, pattern_text in patterns.items():
            compressed = compressed.replace(pattern_text, pattern_id)
        
        compressed_size = len(compressed)
        print(f"   Compressed to {compressed_size} chars")
        
        # Step 4: Check if we need more compression
        current_tokens = self.expander.calculate_tokens(compressed)
        print(f"\n📏 Token Check:")
        print(f"   Current: {current_tokens} tokens")
        print(f"   Target: {target_tokens} tokens")
        
        if current_tokens > target_tokens:
            # Need more aggressive compression
            compression_needed = current_tokens / target_tokens
            print(f"   Need {compression_needed:.1f}x more compression")
            
            if not self.max_compression or compression_needed <= self.max_compression:
                # Can compress more
                compressed = self._compress_more(compressed, compression_needed)
            else:
                print(f"   ⚠️ Would need {compression_needed:.1f}x but capped at {self.max_compression}x")
        
        # Step 5: ACTUALLY EXPAND PATTERNS
        print("\n🔧 Pattern Expansion:")
        expanded = self.expander.expand_all_patterns(compressed, patterns)
        
        # Step 6: VERIFY no patterns remain
        print("\n✅ Verification:")
        if self.expander.verify_no_patterns(expanded):
            print("   ✅ NO patterns in output")
        else:
            raise Exception("PATTERNS STILL IN OUTPUT!")
        
        # Step 7: Final token count (SINGLE SOURCE)
        final_tokens = self.expander.calculate_tokens(expanded)
        final_size = len(expanded)
        
        print(f"\n📊 FINAL RESULTS:")
        print(f"   Size: {final_size} chars")
        print(f"   Tokens: {final_tokens} (using {self.expander.chars_per_token} chars/token)")
        print(f"   Fits in context: {'✅' if final_tokens <= target_tokens else '❌'}")
        
        return {
            'content': expanded,  # FULLY EXPANDED - NO PATTERNS
            'tokens': final_tokens,  # SINGLE CALCULATION
            'size': final_size,
            'within_budget': final_tokens <= target_tokens,
            'patterns_expanded': len(patterns),
            'compression_ratio': sum(len(c) for c in files.values()) / max(1, final_size)
        }
    
    def _extract_patterns(self, content: str) -> Dict[str, str]:
        """Extract patterns for compression"""
        patterns = {}
        pattern_id = 0
        
        # Find repeated lines
        lines = content.split('\n')
        from collections import Counter
        line_counts = Counter(lines)
        
        for line, count in line_counts.items():
            if count >= 2 and len(line) > 20:
                pattern_id += 1
                patterns[f"@L{pattern_id}"] = line
        
        return patterns
    
    def _compress_more(self, content: str, factor: float) -> str:
        """Apply more aggressive compression with limit"""
        # Respect max compression limit
        actual_factor = min(factor, self.max_compression or 30.0)
        
        if actual_factor != factor:
            print(f"   ⚠️ Capping compression from {factor:.1f}x to {actual_factor:.1f}x")
        
        target_size = int(len(content) / actual_factor)
        # Ensure minimum size
        target_size = max(target_size, self.min_chars_per_file * 10)  # Allow for multiple files
        
        if target_size >= len(content):
            return content
        
        return content[:target_size] + "\n# [Truncated for context limit]"


def test_emergency_fix():
    """Test the emergency fix"""
    
    print("🧪 TESTING EMERGENCY FIX")
    print("="*60)
    
    # Test files
    test_files = {
        'critical.py': "def process():\n    return data\n" * 100,
        'support.py': "class Helper:\n    pass\n" * 50,
        'reference.py': "# Utility functions\n" * 20
    }
    
    # Test without compression cap
    pipeline = FixedCompressionPipeline(max_compression=None)
    result = pipeline.compress_for_generation(test_files, target_tokens=1000)
    
    print("\n✅ TEST RESULTS:")
    print(f"   Content size: {result['size']} chars")
    print(f"   Token count: {result['tokens']} tokens")
    print(f"   Within budget: {result['within_budget']}")
    patterns_found = bool(re.findall(r'@[A-Z]\d+', result['content']))
    print(f"   Patterns in output: {patterns_found}")
    
    # Verify no patterns
    if '@L' in result['content'] or '@S' in result['content']:
        print("   ❌ FAILED: Patterns still in output!")
        return False
    else:
        print("   ✅ SUCCESS: No patterns in output!")
        return True


if __name__ == "__main__":
    import sys
    success = test_emergency_fix()
    sys.exit(0 if success else 1)
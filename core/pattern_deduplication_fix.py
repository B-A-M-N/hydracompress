#!/usr/bin/env python3
"""
Pattern Deduplication Fix for HydraCompress
Fixes the issue where pattern references are counted as duplicates
"""

import re
import random
from typing import Dict, List, Tuple, Set
from collections import Counter

class PatternDeduplicationFix:
    """
    Fix the issue where pattern references are counted as duplicates
    """
    
    def __init__(self):
        self.pattern_registry = {}
        self.reference_tracker = {}
        
    def apply_patterns_correctly(self, content: str, patterns: dict) -> str:
        """
        Apply patterns WITHOUT creating duplicate references
        """
        # Track which patterns have been applied
        applied = set()
        compressed = content
        
        # Sort patterns by length (longest first) to avoid nested replacements
        sorted_patterns = sorted(patterns.items(), 
                                key=lambda x: len(x[0]), 
                                reverse=True)
        
        for original, pattern_id in sorted_patterns:
            if pattern_id not in applied:
                # Only replace if it actually saves space
                occurrences = compressed.count(original)
                original_size = len(original) * occurrences
                compressed_size = len(pattern_id) * occurrences + len(original)
                
                if original_size > compressed_size:
                    compressed = compressed.replace(original, pattern_id)
                    applied.add(pattern_id)
                    self.pattern_registry[pattern_id] = original
        
        return compressed
    
    def detect_false_duplicates(self, lines: list, pattern_dict: dict = None) -> dict:
        """
        Don't count pattern references or whitespace as duplicates
        Uses dynamic pattern detection for any codebase
        """
        real_duplicates = {}
        pattern_refs = set()
        
        for line in lines:
            # CRITICAL: Skip whitespace-only lines completely
            if not line.strip() or line.isspace() or all(c in ' \t' for c in line):
                continue
                
            # Check if this is a pattern reference (dynamically)
            if self.is_pattern_reference(line, pattern_dict):
                pattern_refs.add(line)
            else:
                # Count real duplicates
                real_duplicates[line] = real_duplicates.get(line, 0) + 1
        
        # Only return actual duplicates, not pattern references or whitespace
        return {line: count for line, count in real_duplicates.items() 
                if count > 1 and line not in pattern_refs and line.strip()}
    
    def is_pattern_reference(self, line: str, pattern_dict: dict = None) -> bool:
        """
        Dynamically check if a line is a pattern reference
        Works with any pattern token format from any codebase
        """
        stripped = line.strip()
        
        # Method 1: If we have a pattern dictionary, check if line is a known token
        if pattern_dict and stripped in pattern_dict:
            return True
        
        # Method 2: Dynamic pattern detection - any @ followed by alphanumeric
        # This catches ANY pattern format: @L1, @PAT_001, @CUSTOM_42, etc.
        if stripped.startswith('@'):
            # More flexible regex that matches any @ pattern token
            # Matches: @ABC123, @L1, @pattern_42, @ANYTHING_123, etc.
            if re.match(r'^@[A-Za-z_]+[\w]*\d*$', stripped):
                return True
            # Also match numbered patterns like @P0, @SP1, etc.
            if re.match(r'^@[A-Z]+\d+$', stripped):
                return True
        
        return False
    
    def validate_compression(self, original: str, compressed: str, patterns: dict) -> dict:
        """
        Validate that compression doesn't create false duplicates
        """
        original_lines = original.split('\n')
        compressed_lines = compressed.split('\n')
        
        # Get real duplicates in original
        original_duplicates = {}
        for line in original_lines:
            if line.strip() and not self.is_pattern_reference(line):
                original_duplicates[line] = original_duplicates.get(line, 0) + 1
        
        # Get what appears to be duplicates in compressed (excluding pattern refs)
        compressed_duplicates = self.detect_false_duplicates(compressed_lines)
        
        # Report issues
        issues = {
            'false_duplicates': [],
            'pattern_explosion': [],
            'unexpanded_patterns': []
        }
        
        # Check for pattern explosion
        pattern_counts = Counter(compressed_lines)
        for line, count in pattern_counts.items():
            if self.is_pattern_reference(line) and count > 50:
                issues['pattern_explosion'].append({
                    'pattern': line,
                    'count': count
                })
        
        # Check for unexpanded critical patterns
        for line in compressed_lines:
            if self.is_pattern_reference(line) and line in patterns:
                original_content = patterns[line]
                if any(kw in original_content for kw in ['def ', 'class ', '__init__']):
                    issues['unexpanded_patterns'].append(line)
        
        return issues


class PatternExpansionForGeneration:
    """
    Expand patterns back to code for generation tasks
    """
    
    def __init__(self):
        self.expansion_cache = {}
        
    def prepare_for_generation(self, compressed_content: str, 
                              pattern_registry: dict,
                              task: str = 'generate') -> str:
        """
        Dynamically expand patterns back to code for generation tasks
        Works with any pattern token format from any codebase
        """
        if task not in ['generate', 'combine', 'debug', 'create', 'build', 'troubleshoot']:
            return compressed_content
            
        # Expand patterns for code generation
        expanded = compressed_content
        lines = expanded.split('\n')
        expanded_lines = []
        
        # Process each line, looking for ANY pattern tokens dynamically
        for line in lines:
            stripped = line.strip()
            
            # Check if this line is a pattern token (dynamically)
            if stripped in pattern_registry:
                # Found a pattern token - expand it
                original_code = pattern_registry[stripped]
                # Preserve indentation
                indent = line[:len(line) - len(line.lstrip())]
                expanded_lines.append(indent + original_code)
            else:
                # Check for inline patterns within the line
                line_to_add = line
                for pattern_token, original_code in pattern_registry.items():
                    if pattern_token in line_to_add:
                        line_to_add = line_to_add.replace(pattern_token, original_code)
                expanded_lines.append(line_to_add)
        
        return '\n'.join(expanded_lines)
    
    def identify_code_patterns(self, registry: dict) -> dict:
        """
        Identify which patterns contain actual code vs structure
        """
        code_patterns = {}
        
        for pattern_id, content in registry.items():
            # Code indicators
            if any(indicator in content for indicator in [
                'def ', 'class ', 'return ', 'self.', 
                'import ', 'from ', '= ', '()', '[]', '{}',
                '__init__', '__main__', 'async def'
            ]):
                code_patterns[pattern_id] = content
        
        return code_patterns
    
    def selective_expansion(self, content: str, patterns: dict, 
                          preserve_ratio: float = 0.8) -> str:
        """
        Selectively expand patterns based on importance
        """
        lines = content.split('\n')
        expanded_lines = []
        
        for line in lines:
            stripped = line.strip()
            if stripped in patterns:
                # Decide whether to expand
                original = patterns[stripped]
                
                # Always expand for function definitions and classes
                if any(kw in original for kw in ['def ', 'class ', '__init__', 'async def']):
                    expanded_lines.append(original)
                # Randomly expand based on preserve_ratio
                elif random.random() < preserve_ratio:
                    expanded_lines.append(original)
                else:
                    expanded_lines.append(line)  # Keep compressed
            else:
                expanded_lines.append(line)
        
        return '\n'.join(expanded_lines)
    
    def expand_critical_sections(self, content: str, patterns: dict) -> str:
        """
        Expand only the most critical code sections
        """
        lines = content.split('\n')
        result = []
        in_critical_section = False
        
        for i, line in enumerate(lines):
            # Detect critical sections
            if any(marker in line for marker in ['# CRITICAL:', '# MAIN:', '# CORE:']):
                in_critical_section = True
            elif line.startswith('# ==='):
                in_critical_section = False
            
            # Expand patterns in critical sections
            if in_critical_section and line.strip() in patterns:
                result.append(patterns[line.strip()])
            else:
                result.append(line)
        
        return '\n'.join(result)
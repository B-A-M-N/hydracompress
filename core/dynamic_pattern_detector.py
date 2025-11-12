#!/usr/bin/env python3
"""
Dynamic Pattern Detection System for HydraCompress
Automatically finds and extracts patterns unique to each codebase
No static patterns - fully adaptive to any code structure
"""

import re
import hashlib
from typing import Dict, List, Tuple, Set
from collections import Counter, defaultdict
from dataclasses import dataclass
import math

@dataclass
class DynamicPattern:
    """Represents a dynamically detected pattern"""
    content: str
    frequency: int
    length: int
    token: str
    savings: int
    pattern_type: str  # 'line', 'block', 'expression', 'string', etc.

class DynamicPatternDetector:
    """
    Dynamically detects and extracts patterns from any codebase
    Adapts thresholds and patterns based on codebase characteristics
    NOW SUPPORTS ALL PROGRAMMING LANGUAGES
    """
    
    def __init__(self, language: str = 'auto'):
        self.pattern_counter = 1000  # Start at 1000 to avoid conflicts with doc examples
        self.detected_patterns = []
        self.pattern_map = {}
        self.max_pattern_size = 5120  # Maximum 5KB per pattern
        self.language = language
        self.language_profiles = self._init_language_profiles()
    
    def _init_language_profiles(self) -> Dict:
        """Initialize universal language profiles"""
        return {
            'python': {
                'comment': '#',
                'function': r'def\s+\w+\s*\(',
                'class': r'class\s+\w+',
                'import': r'^(import |from )',
                'block_style': 'indent',
                'string_quotes': ['"""', "'''", '"', "'"]
            },
            'javascript': {
                'comment': '//',
                'function': r'(function\s+\w+|const\s+\w+\s*=\s*\(|let\s+\w+\s*=\s*\()',
                'class': r'class\s+\w+',
                'import': r'(import |require\()',
                'block_style': 'braces',
                'string_quotes': ['"', "'", '`']
            },
            'java': {
                'comment': '//',
                'function': r'(public|private|protected)?\s*\w+\s+\w+\s*\(',
                'class': r'(public |private )?(class|interface)\s+\w+',
                'import': r'^import\s+',
                'block_style': 'braces',
                'string_quotes': ['"']
            },
            'go': {
                'comment': '//',
                'function': r'func\s+(\(\w+\s+\*?\w+\)\s+)?\w+\s*\(',
                'class': r'type\s+\w+\s+struct',
                'import': r'^import\s+',
                'block_style': 'braces',
                'string_quotes': ['"', "'", '`']
            },
            'rust': {
                'comment': '//',
                'function': r'fn\s+\w+\s*\(',
                'class': r'(struct|enum|trait)\s+\w+',
                'import': r'^use\s+',
                'block_style': 'braces',
                'string_quotes': ['"', "'"]
            },
            'cpp': {
                'comment': '//',
                'function': r'\w+\s+\w+\s*\([^)]*\)\s*\{',
                'class': r'class\s+\w+',
                'import': r'^#include',
                'block_style': 'braces',
                'string_quotes': ['"', "'"]
            },
            'universal': {  # Fallback for unknown languages
                'comment': '//',  # Most common
                'function': r'(\w+)\s*\([^)]*\)\s*[\{:\n]',
                'class': r'(class|struct|interface|type)\s+\w+',
                'import': r'^(import|include|require|use|using)',
                'block_style': 'mixed',
                'string_quotes': ['"', "'"]
            }
        }
    
    def detect_language(self, content: str, filename: str = None) -> str:
        """Auto-detect programming language"""
        if self.language != 'auto':
            return self.language
            
        # Extension-based detection
        if filename:
            import os
            ext = os.path.splitext(filename)[1].lower()
            ext_map = {
                '.py': 'python',
                '.js': 'javascript', '.jsx': 'javascript', '.ts': 'javascript', '.tsx': 'javascript',
                '.java': 'java',
                '.go': 'go',
                '.rs': 'rust',
                '.cpp': 'cpp', '.cc': 'cpp', '.cxx': 'cpp', '.c': 'cpp', '.h': 'cpp', '.hpp': 'cpp',
                '.rb': 'ruby',
                '.php': 'php',
                '.cs': 'csharp',
                '.swift': 'swift',
                '.kt': 'kotlin',
                '.scala': 'scala',
                '.r': 'r',
                '.m': 'matlab',
                '.jl': 'julia'
            }
            if ext in ext_map:
                return ext_map[ext]
        
        # Content-based detection
        signatures = {
            'python': ['def ', 'import ', 'from ', 'class ', '    ', 'elif ', '__init__'],
            'javascript': ['function', 'const ', 'let ', 'var ', '=>', 'async ', 'await '],
            'java': ['public class', 'private ', 'protected ', 'package ', 'void ', 'String '],
            'go': ['package ', 'func ', 'import (', 'var ', 'type ', 'interface{'],
            'rust': ['fn ', 'use ', 'impl ', 'trait ', 'mut ', 'pub ', 'mod '],
            'cpp': ['#include', 'namespace', 'std::', 'template', 'cout', 'nullptr']
        }
        
        scores = {}
        for lang, patterns in signatures.items():
            score = sum(1 for p in patterns if p in content)
            scores[lang] = score
        
        if scores:
            detected = max(scores, key=scores.get)
            if scores[detected] > 2:  # Confidence threshold
                return detected
        
        return 'universal'  # Fallback
        
    def analyze_codebase(self, content: str) -> Dict:
        """
        Analyze codebase to determine optimal deduplication strategy
        """
        lines = content.split('\n')
        total_lines = len(lines)
        unique_lines = len(set(lines))
        
        # Calculate duplication metrics
        duplication_ratio = 1 - (unique_lines / max(1, total_lines))
        
        # Find most duplicated elements
        line_counts = Counter(lines)
        top_duplicates = line_counts.most_common(20)
        
        # More aggressive thresholds for better compression
        # Adjust based on both size AND duplication ratio
        if total_lines < 500 or duplication_ratio < 0.2:
            # Very small file or low duplication - be aggressive
            min_frequency = 2
            min_length = 8
        elif total_lines < 1000:
            min_frequency = 2
            min_length = 10
        elif total_lines < 10000:
            min_frequency = 3
            min_length = 12
        else:
            min_frequency = 4
            min_length = 15
        
        return {
            'total_lines': total_lines,
            'unique_lines': unique_lines,
            'duplication_ratio': duplication_ratio,
            'top_duplicates': top_duplicates,
            'suggested_min_frequency': min_frequency,
            'suggested_min_length': min_length,
            'estimated_savings': self._estimate_savings(top_duplicates)
        }
    
    def detect_patterns(self, content: str, adaptive: bool = True, mode: str = 'balanced', 
                       for_generation: bool = False, filename: str = None) -> List[DynamicPattern]:
        """
        Dynamically detect all patterns in content - UNIVERSAL LANGUAGE SUPPORT
        
        Args:
            content: The content to analyze
            adaptive: Whether to use adaptive thresholds based on content analysis
            mode: Compression mode - 'aggressive', 'balanced', or 'conservative'
            for_generation: If True, skip documentation/comment patterns
            filename: Optional filename for language detection
        """
        # Auto-detect language
        detected_lang = self.detect_language(content, filename)
        profile = self.language_profiles.get(detected_lang, self.language_profiles['universal'])
        
        patterns = []
        
        # Analyze the codebase first if adaptive
        if adaptive:
            analysis = self.analyze_codebase(content)
            min_frequency = analysis['suggested_min_frequency']
            min_length = analysis['suggested_min_length']
        else:
            min_frequency = 3
            min_length = 15
        
        # Adjust thresholds based on mode
        if mode == 'aggressive':
            min_frequency = max(2, min_frequency - 1)
            min_length = max(5, min_length - 5)
        elif mode == 'conservative':
            min_frequency = min_frequency + 1
            min_length = min_length + 5
        
        # 1. Line-level patterns (most common) - pass for_generation flag
        patterns.extend(self._detect_line_patterns(content, min_frequency, min_length, for_generation))
        
        # 2. Multi-line block patterns
        patterns.extend(self._detect_block_patterns(content, min_frequency, min_length * 2))
        
        # 3. Expression patterns (assignments, conditions, etc.) - with language profile
        patterns.extend(self._detect_expression_patterns(content, min_frequency, min_length, profile))
        
        # 4. String literal patterns
        patterns.extend(self._detect_string_patterns(content, max(2, min_frequency - 1)))
        
        # 5. Structural patterns (functions, classes, decorators)
        # Pass for_generation flag to skip structural patterns for generation
        patterns.extend(self._detect_structural_patterns(content, min_frequency, for_generation))
        
        # Sort by savings potential (frequency * length)
        patterns.sort(key=lambda p: p.savings, reverse=True)
        
        # Filter overlapping patterns
        self.detected_patterns = self._filter_overlapping_patterns(patterns)
        
        return self.detected_patterns
    
    def _detect_line_patterns(self, content: str, min_freq: int, min_length: int, 
                             for_generation: bool = False) -> List[DynamicPattern]:
        """Detect duplicate lines - but skip whitespace and simple lines"""
        patterns = []
        lines = content.split('\n')
        
        # Filter out whitespace lines BEFORE counting
        filtered_lines = []
        for line in lines:
            # Skip whitespace-only lines from the start
            if line and not all(c in ' \t' for c in line):
                filtered_lines.append(line)
        
        line_counts = Counter(filtered_lines)
        
        for line, count in line_counts.items():
            # CRITICAL: Skip ALL whitespace-only lines including empty lines
            # These create massive token duplication (209x, 178x, 86x duplicates)
            if not line or not line.strip():
                continue
                
            # Skip lines that are JUST indentation/whitespace
            if all(c in ' \t' for c in line):
                continue
            
            # Also skip lines that are just whitespace followed by common syntax
            stripped = line.strip()
            if not stripped or len(stripped) < 3:
                continue
            
            if count >= min_freq and len(stripped) >= min_length:
                # Skip import lines (handle separately)
                if line.strip().startswith(('import ', 'from ')):
                    continue
                
                # FOR GENERATION: Skip ALL documentation patterns
                if for_generation:
                    # Skip any line that looks like documentation
                    if any(doc_marker in stripped for doc_marker in [
                        '"""', "'''", 'Args:', 'Returns:', 'Note:', 'Example:',
                        'Parameters:', 'Raises:', 'TODO:', 'FIXME:', 'WARNING:',
                        '@param', '@return', '@throws'
                    ]):
                        continue
                    # Skip comment lines
                    if stripped.startswith('#'):
                        continue
                
                # Skip lines that are just punctuation or very simple
                stripped = line.strip()
                # Special handling for docstring delimiters - NEVER replace these
                # They appear hundreds of times but replacing them causes more problems
                if stripped in ['"""', "'''"]:
                    continue  # Always skip docstring delimiters
                    
                if stripped in ['{', '}', '[', ']', '(', ')', 'pass', 'return', 'continue', 'break', 
                               'else:', 'try:', 'except:', 'finally:', 'Args:', 'Returns:', 'Note:']:
                    # For very common simple lines, only replace if MASSIVE duplication AND worthwhile
                    if count < 100 or len(line) < 10:
                        continue
                    
                # Ensure counter is high enough to avoid doc pattern conflicts
                if self.pattern_counter < 1000:
                    self.pattern_counter = 1000
                    
                token = f"@L{self.pattern_counter}"
                self.pattern_counter += 1
                
                savings = (len(line) * count) - (len(token) * count + len(line))
                
                # Dynamic threshold based on frequency
                # Much higher thresholds for very frequent patterns to avoid token explosion
                if count > 200:
                    min_savings = 500  # Extremely high threshold for ultra-frequent patterns
                elif count > 100:
                    min_savings = 300  # Very high threshold for super frequent patterns
                elif count > 50:
                    min_savings = 150
                elif count > 20:
                    min_savings = 50
                else:
                    min_savings = 20
                
                if savings > min_savings and len(line) <= self.max_pattern_size:
                    patterns.append(DynamicPattern(
                        content=line,
                        frequency=count,
                        length=len(line),
                        token=token,
                        savings=savings,
                        pattern_type='line'
                    ))
        
        return patterns
    
    def _detect_block_patterns(self, content: str, min_freq: int, min_length: int) -> List[DynamicPattern]:
        """Detect duplicate multi-line blocks"""
        patterns = []
        
        # Find indented blocks - but exclude pure whitespace blocks
        block_pattern = r'((?:^[ \t]+\S.*\n)+)'  # Require at least one non-whitespace char per line
        blocks = re.findall(block_pattern, content, re.MULTILINE)
        block_counts = Counter(blocks)
        
        for block, count in block_counts.items():
            # Skip blocks that are mostly whitespace
            if not block.strip() or len(block.strip()) < len(block) * 0.3:
                continue
                
            if count >= min_freq and len(block) >= min_length:
                # Ensure high counter for blocks
                if self.pattern_counter < 1000:
                    self.pattern_counter = 1000
                token = f"@B{self.pattern_counter}"
                self.pattern_counter += 1
                
                savings = (len(block) * count) - (len(token) * count + len(block))
                
                if savings > 20 and len(block) <= self.max_pattern_size:  # Higher threshold for blocks
                    patterns.append(DynamicPattern(
                        content=block,
                        frequency=count,
                        length=len(block),
                        token=token,
                        savings=savings,
                        pattern_type='block'
                    ))
        
        return patterns
    
    def _detect_expression_patterns(self, content: str, min_freq: int, min_length: int, 
                                   language_profile: Dict = None) -> List[DynamicPattern]:
        """Detect duplicate expressions and statements - UNIVERSAL"""
        patterns = []
        
        # Universal expression patterns that work across languages
        universal_patterns = [
            (r'(\w+\s*=\s*[^=\n;]+)', 'assignment'),  # Works for most languages
            (r'(return\s+[^;\n]+)', 'return'),
            (r'(\w+\([^)]*\))', 'call'),
        ]
        
        # Language-specific patterns
        if language_profile and language_profile.get('block_style') == 'indent':
            # Python-style
            expression_patterns = universal_patterns + [
                (r'(if\s+[^:]+:)', 'condition'),
                (r'(for\s+\w+\s+in\s+[^:]+:)', 'loop'),
                (r'(self\.\w+\s*=\s*[^=\n]+)', 'self_assignment'),
                (r'(raise\s+\w+[^\n]*)', 'exception'),
            ]
        elif language_profile and language_profile.get('block_style') == 'braces':
            # C-style languages
            expression_patterns = universal_patterns + [
                (r'(if\s*\([^)]+\)\s*\{)', 'condition'),
                (r'(for\s*\([^)]+\)\s*\{)', 'loop'),
                (r'(while\s*\([^)]+\)\s*\{)', 'loop'),
                (r'(this\.\w+\s*=\s*[^;]+)', 'this_assignment'),
                (r'(throw\s+\w+[^;]*)', 'exception'),
            ]
        else:
            expression_patterns = universal_patterns
        
        for pattern_regex, pattern_type in expression_patterns:
            matches = re.findall(pattern_regex, content)
            match_counts = Counter(matches)
            
            for match, count in match_counts.items():
                if count >= min_freq and len(match) >= min_length:
                    # Ensure high counter for expressions
                    if self.pattern_counter < 1000:
                        self.pattern_counter = 1000
                    token = f"@E{self.pattern_counter}"
                    self.pattern_counter += 1
                    
                    savings = (len(match) * count) - (len(token) * count + len(match))
                    
                    if savings > 10 and len(match) <= self.max_pattern_size:
                        patterns.append(DynamicPattern(
                            content=match,
                            frequency=count,
                            length=len(match),
                            token=token,
                            savings=savings,
                            pattern_type=f'expr_{pattern_type}'
                        ))
        
        return patterns
    
    def _detect_string_patterns(self, content: str, min_freq: int) -> List[DynamicPattern]:
        """Detect duplicate string literals"""
        patterns = []
        
        # Find string literals
        string_pattern = r'(["\'][^"\']{10,}["\'])'
        strings = re.findall(string_pattern, content)
        string_counts = Counter(strings)
        
        for string, count in string_counts.items():
            if count >= min_freq:
                # Ensure high counter for strings
                if self.pattern_counter < 1000:
                    self.pattern_counter = 1000
                token = f"@S{self.pattern_counter}"
                self.pattern_counter += 1
                
                savings = (len(string) * count) - (len(token) * count + len(string))
                
                if savings > 15 and len(string) <= self.max_pattern_size:
                    patterns.append(DynamicPattern(
                        content=string,
                        frequency=count,
                        length=len(string),
                        token=token,
                        savings=savings,
                        pattern_type='string'
                    ))
        
        return patterns
    
    def _detect_structural_patterns(self, content: str, min_freq: int, for_generation: bool = False) -> List[DynamicPattern]:
        """Detect duplicate structural elements (functions, classes, etc.)"""
        patterns = []
        
        # FOR GENERATION: Skip structural patterns entirely - preserve all signatures
        if for_generation:
            return []  # Never replace structural elements for generation
        
        # Function definitions
        func_pattern = r'(def\s+\w+\s*\([^)]*\):[^\n]*(?:\n(?:[ \t]+.*|\s*\n))*)'
        functions = re.findall(func_pattern, content)
        func_counts = Counter(functions)
        
        for func, count in func_counts.items():
            if count >= min_freq:
                # Ensure high counter for functions
                if self.pattern_counter < 1000:
                    self.pattern_counter = 1000
                token = f"@F{self.pattern_counter}"
                self.pattern_counter += 1
                
                savings = (len(func) * count) - (len(token) * count + len(func))
                
                if savings > 30 and len(func) <= self.max_pattern_size:
                    patterns.append(DynamicPattern(
                        content=func,
                        frequency=count,
                        length=len(func),
                        token=token,
                        savings=savings,
                        pattern_type='function'
                    ))
        
        # Class definitions
        class_pattern = r'(class\s+\w+[^:]*:[^\n]*(?:\n(?:[ \t]+.*|\s*\n))*)'
        classes = re.findall(class_pattern, content)
        class_counts = Counter(classes)
        
        for cls, count in class_counts.items():
            if count >= min_freq:
                # Ensure high counter for classes
                if self.pattern_counter < 1000:
                    self.pattern_counter = 1000
                token = f"@C{self.pattern_counter}"
                self.pattern_counter += 1
                
                savings = (len(cls) * count) - (len(token) * count + len(cls))
                
                if savings > 50 and len(cls) <= self.max_pattern_size:
                    patterns.append(DynamicPattern(
                        content=cls,
                        frequency=count,
                        length=len(cls),
                        token=token,
                        savings=savings,
                        pattern_type='class'
                    ))
        
        # Decorators
        decorator_pattern = r'(@\w+(?:\([^)]*\))?)'
        decorators = re.findall(decorator_pattern, content)
        decorator_counts = Counter(decorators)
        
        for decorator, count in decorator_counts.items():
            if count >= min_freq * 2:  # Higher threshold for decorators
                # Ensure high counter for decorators
                if self.pattern_counter < 1000:
                    self.pattern_counter = 1000
                token = f"@D{self.pattern_counter}"
                self.pattern_counter += 1
                
                savings = (len(decorator) * count) - (len(token) * count + len(decorator))
                
                if savings > 10 and len(decorator) <= self.max_pattern_size:
                    patterns.append(DynamicPattern(
                        content=decorator,
                        frequency=count,
                        length=len(decorator),
                        token=token,
                        savings=savings,
                        pattern_type='decorator'
                    ))
        
        return patterns
    
    def _filter_overlapping_patterns(self, patterns: List[DynamicPattern]) -> List[DynamicPattern]:
        """Remove overlapping patterns and validate pattern quality"""
        filtered = []
        used_content = set()
        token_frequency = {}
        
        for pattern in patterns:
            # Skip patterns that would create problematic tokens
            # Don't create patterns for content that's mostly whitespace
            if len(pattern.content.strip()) < len(pattern.content) * 0.3:
                continue
            
            # Check if this pattern's content overlaps with already selected patterns
            pattern_hash = hashlib.md5(pattern.content.encode()).hexdigest()
            
            if pattern_hash not in used_content:
                # Track token usage to prevent explosion
                if pattern.frequency > 100:
                    # For very frequent patterns, be more selective
                    if pattern.savings < pattern.frequency * 2:
                        continue  # Skip if savings aren't substantial
                
                filtered.append(pattern)
                used_content.add(pattern_hash)
                
                # Track how many times each token type will appear
                token_prefix = pattern.token[:2]  # e.g., '@L', '@B', etc.
                token_frequency[token_prefix] = token_frequency.get(token_prefix, 0) + pattern.frequency
                
                # If a token type is getting too frequent, skip future patterns of that type
                # Lower threshold to prevent token explosion
                if token_frequency[token_prefix] > 200:
                    # Filter out future patterns of this type
                    patterns = [p for p in patterns if not p.token.startswith(token_prefix)]
                
                # Also mark substrings as used to avoid nested replacements
                for other in patterns:
                    if pattern.content in other.content and pattern != other:
                        other_hash = hashlib.md5(other.content.encode()).hexdigest()
                        used_content.add(other_hash)
        
        return filtered
    
    def _estimate_savings(self, top_duplicates: List[Tuple[str, int]]) -> int:
        """Estimate potential savings from deduplication"""
        total_savings = 0
        
        for content, count in top_duplicates[:10]:  # Top 10 duplicates
            if len(content) > 10:  # Skip very short lines
                token_length = 5  # Approximate token length
                savings = (len(content) * count) - (token_length * count + len(content))
                if savings > 0:
                    total_savings += savings
        
        return total_savings
    
    def apply_patterns(self, content: str, patterns: List[DynamicPattern] = None, verbose: bool = True) -> Tuple[str, Dict[str, str], int]:
        """
        Apply detected patterns to compress content with multi-pass optimization
        
        Returns:
            compressed: Content with patterns replaced
            pattern_dict: Dictionary of token -> pattern mappings
            total_savings: Total characters saved
        """
        if patterns is None:
            patterns = self.detect_patterns(content)
        
        # Filter out patterns that appear in documentation/examples
        # These cause issues when they appear in docstrings
        doc_pattern_prefixes = ['@ABC', '@TEST', '@S123', '@L1', '@PAT_', '@PATTERN_']
        
        compressed = content
        pattern_dict = {}
        total_savings = 0
        applied_patterns = []
        
        # First pass: Apply patterns in order of savings
        for pattern in patterns:
            # Skip if pattern content looks like a documentation example
            if any(doc_pat in pattern.content for doc_pat in doc_pattern_prefixes):
                continue  # Skip documentation patterns
            
            # Also skip if the pattern token itself is a doc pattern
            if pattern.token.startswith('@PAT'):
                try:
                    pat_num = int(pattern.token[4:])
                    if pat_num < 100:  # Skip low-numbered PAT patterns
                        continue
                except:
                    pass
                
            if pattern.content in compressed:
                # Count actual occurrences
                actual_count = compressed.count(pattern.content)
                
                if actual_count >= 2:  # Only replace if still appears multiple times
                    # Check if replacement would create more duplication
                    # Skip if the token would appear too many times
                    token_count = compressed.count(pattern.token)
                    if token_count == 0 or actual_count > token_count * 2:
                        compressed = compressed.replace(pattern.content, pattern.token)
                        pattern_dict[pattern.token] = pattern.content
                        applied_patterns.append((pattern, actual_count))
                        
                        # Calculate actual savings
                        actual_savings = (len(pattern.content) * actual_count) - \
                                       (len(pattern.token) * actual_count + len(pattern.content))
                        total_savings += actual_savings
        
        # Second pass: Check if pattern tokens themselves are duplicated
        # If so, create higher-level patterns BUT be very selective
        lines = compressed.split('\n')
        line_counts = Counter(lines)
        
        secondary_patterns = {}
        for line, count in line_counts.items():
            # Only create secondary patterns for VERY frequent token lines
            # and only if it provides significant savings
            if count > 50 and any(token in line for token in pattern_dict.keys()):
                # Check if this would actually save space
                secondary_token = f"@SP{len(secondary_patterns)}"
                potential_savings = (len(line) * count) - (len(secondary_token) * count + len(line))
                
                # Only apply if we save at least 100 chars
                if potential_savings > 100 and len(line) > 15:
                    secondary_patterns[secondary_token] = line
                    compressed = compressed.replace(line, secondary_token)
                    total_savings += potential_savings
        
        # Merge secondary patterns into main dictionary
        pattern_dict.update(secondary_patterns)
        
        # Only print if verbose
        if verbose:
            for pattern, count in applied_patterns[:10]:  # Show top 10
                print(f"   ✅ Replaced {count}x {pattern.pattern_type}: "
                      f"'{pattern.content[:30]}...' with {pattern.token} "
                      f"(saved {(len(pattern.content) * count) - (len(pattern.token) * count + len(pattern.content))} chars)")
            
            if secondary_patterns:
                print(f"   🔄 Applied {len(secondary_patterns)} secondary patterns for token deduplication")
        
        return compressed, pattern_dict, total_savings
    
    def generate_pattern_header(self, pattern_dict: Dict[str, str]) -> str:
        """Generate a header documenting the patterns used"""
        if not pattern_dict:
            return ""
        
        header = ["# DYNAMIC PATTERN DICTIONARY:", "# Automatically detected patterns for this codebase:"]
        
        # Group patterns by type
        by_type = defaultdict(list)
        for token, content in pattern_dict.items():
            if token.startswith('@L'):
                by_type['Lines'].append((token, content))
            elif token.startswith('@B'):
                by_type['Blocks'].append((token, content))
            elif token.startswith('@E'):
                by_type['Expressions'].append((token, content))
            elif token.startswith('@S'):
                by_type['Strings'].append((token, content))
            elif token.startswith('@F'):
                by_type['Functions'].append((token, content))
            elif token.startswith('@C'):
                by_type['Classes'].append((token, content))
            elif token.startswith('@D'):
                by_type['Decorators'].append((token, content))
        
        for pattern_type, items in by_type.items():
            if items:
                header.append(f"# {pattern_type}:")
                for token, content in items[:5]:  # Show first 5 of each type
                    preview = content[:50].replace('\n', '\\n')
                    if len(content) > 50:
                        preview += '...'
                    header.append(f"#   {token} = {repr(preview)}")
        
        header.append("")
        return '\n'.join(header)
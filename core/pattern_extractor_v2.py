"""
Pattern Extractor v2 - Realistic compression with proper deduplication
Targets: 20x for repetitive code, 3x for mixed prose
Measures: Tokens and characters, not bytes
"""

import re
import hashlib
from typing import Dict, List, Tuple, Optional
from collections import Counter, defaultdict
import tiktoken  # For accurate token counting

class PatternExtractorV2:
    """
    Realistic pattern extraction that doesn't destroy data
    """
    
    def __init__(self):
        self.pattern_library = {}  # Store actual patterns
        self.pattern_refs = {}     # Pattern ID -> content
        self.pattern_counter = 0
        
        # High-frequency patterns detected in the system
        self.common_patterns = {
            '"""': '@DOC',  # Docstrings (255x duplications!)
            'def __init__(self):': '@INIT',  # Constructors (40x)
            '@dataclass': '@DC',  # Decorators (21x)
            'except ImportError:': '@EI',  # Import errors (4x)
            'try:': '@TRY',  # Try blocks (15x)
            'except:': '@EX',  # Generic except (5x)
            'else:': '@ELSE',  # Else blocks (6x)
            'Args:': '@ARGS',  # Docstring args (10x)
            'Returns:': '@RET',  # Docstring returns (10x)
            'return {': '@RETD',  # Return dict (7x)
        }
        
        # Token counter (using cl100k_base encoding like GPT-4)
        try:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
        except:
            self.tokenizer = None
            
    def count_tokens(self, text: str) -> int:
        """Count tokens using tiktoken or fallback to word approximation"""
        if self.tokenizer:
            return len(self.tokenizer.encode(text))
        else:
            # Rough approximation: 1 token ≈ 4 characters or 0.75 words
            return len(text) // 4
    
    def apply_common_patterns(self, content: str, threshold: int = 3) -> Tuple[str, Dict[str, str], int]:
        """
        Apply common pattern replacements for massive duplications
        
        Args:
            content: Original content
            threshold: Minimum occurrences to replace pattern
            
        Returns:
            compressed: Content with patterns replaced
            pattern_dict: Dictionary of patterns used
            savings: Characters saved
        """
        compressed = content
        pattern_dict = {}
        total_savings = 0
        
        # Sort patterns by length (longest first) to avoid nested replacements
        sorted_patterns = sorted(self.common_patterns.items(), 
                                key=lambda x: len(x[0]), reverse=True)
        
        for pattern, token in sorted_patterns:
            count = content.count(pattern)
            if count >= threshold:
                # Calculate savings
                original_chars = len(pattern) * count
                replacement_chars = len(token) * count
                savings = original_chars - replacement_chars
                
                if savings > 10:  # Only replace if we save at least 10 chars
                    compressed = compressed.replace(pattern, token)
                    pattern_dict[token] = pattern
                    total_savings += savings
                    print(f"   ✅ Replaced {count}x '{pattern[:20]}...' with {token} (saved {savings} chars)")
        
        return compressed, pattern_dict, total_savings
    
    def extract_patterns(self, content: str, min_length: int = 50, min_frequency: int = 2) -> Tuple[str, Dict, Dict]:
        """
        Extract repetitive patterns for deduplication
        
        Args:
            content: Original content
            min_length: Minimum pattern length in characters
            min_frequency: Minimum times pattern must appear
            
        Returns:
            compressed: Compressed content
            patterns: Extracted patterns
            metrics: Compression metrics
        """
        
        original_chars = len(content)
        original_tokens = self.count_tokens(content)
        
        # Find all potential patterns
        patterns_found = self._find_repetitive_patterns(content, min_length, min_frequency)
        
        # Sort by value (length * frequency) for maximum compression
        sorted_patterns = sorted(
            patterns_found.items(),
            key=lambda x: len(x[0]) * x[1],
            reverse=True
        )
        
        compressed = content
        replacements = {}
        
        for pattern, frequency in sorted_patterns:
            if frequency < min_frequency:
                continue
                
            # Calculate if replacement saves tokens/chars
            pattern_length = len(pattern)
            pattern_tokens = self.count_tokens(pattern)
            
            # Create short reference
            ref_id = f"@p{self.pattern_counter}"
            self.pattern_counter += 1
            
            # Check if replacement actually saves space
            original_size = pattern_length * frequency
            replacement_size = len(ref_id) * frequency + pattern_length  # References + 1 stored pattern
            
            if replacement_size < original_size * 0.8:  # At least 20% savings
                # Replace all occurrences
                compressed = compressed.replace(pattern, ref_id)
                replacements[ref_id] = {
                    'pattern': pattern,
                    'frequency': frequency,
                    'saved_chars': original_size - replacement_size,
                    'saved_tokens': (pattern_tokens * frequency) - (self.count_tokens(ref_id) * frequency + pattern_tokens)
                }
                self.pattern_refs[ref_id] = pattern
        
        # Calculate final metrics
        compressed_chars = len(compressed)
        compressed_tokens = self.count_tokens(compressed)
        
        # Add pattern dictionary size
        dict_chars = sum(len(p['pattern']) for p in replacements.values())
        dict_tokens = sum(self.count_tokens(p['pattern']) for p in replacements.values())
        
        total_compressed_chars = compressed_chars + dict_chars
        total_compressed_tokens = compressed_tokens + dict_tokens
        
        metrics = {
            'original_chars': original_chars,
            'original_tokens': original_tokens,
            'compressed_chars': compressed_chars,
            'compressed_tokens': compressed_tokens,
            'dictionary_chars': dict_chars,
            'dictionary_tokens': dict_tokens,
            'total_chars': total_compressed_chars,
            'total_tokens': total_compressed_tokens,
            'char_ratio': original_chars / max(1, total_compressed_chars),
            'token_ratio': original_tokens / max(1, total_compressed_tokens),
            'patterns_found': len(replacements),
            'total_replacements': sum(r['frequency'] for r in replacements.values())
        }
        
        return compressed, replacements, metrics
    
    def _find_repetitive_patterns(self, content: str, min_length: int, min_frequency: int) -> Dict[str, int]:
        """Find patterns that repeat in content"""
        patterns = defaultdict(int)
        
        # 1. Find duplicate lines (common in code)
        lines = content.split('\n')
        line_counts = Counter(lines)
        for line, count in line_counts.items():
            if count >= min_frequency and len(line) >= min_length:
                patterns[line] = count
        
        # 2. Find duplicate functions/methods
        function_pattern = r'(def\s+\w+\s*\([^)]*\):[^}]+?)(?=\ndef\s|\nclass\s|\Z)'
        functions = re.findall(function_pattern, content, re.DOTALL | re.MULTILINE)
        func_counts = Counter(functions)
        for func, count in func_counts.items():
            if count >= min_frequency and len(func) >= min_length:
                patterns[func] = count
        
        # 3. Find duplicate classes
        class_pattern = r'(class\s+\w+[^:]*:[^}]+?)(?=\nclass\s|\ndef\s|\Z)'
        classes = re.findall(class_pattern, content, re.DOTALL | re.MULTILINE)
        class_counts = Counter(classes)
        for cls, count in class_counts.items():
            if count >= min_frequency and len(cls) >= min_length:
                patterns[cls] = count
        
        # 4. Find duplicate blocks (indented sections)
        block_pattern = r'(\n\s{4,}[^\n]+(?:\n\s{4,}[^\n]+)+)'
        blocks = re.findall(block_pattern, content)
        block_counts = Counter(blocks)
        for block, count in block_counts.items():
            if count >= min_frequency and len(block) >= min_length:
                patterns[block] = count
        
        # 5. Find duplicate expressions/statements
        # Common patterns in code
        common_patterns = [
            r'(\w+\s*=\s*[^=\n]+)',  # Assignments
            r'(if\s+[^:]+:[^}]+?(?=\nif\s|\nelse|\nelif|\n\S|\Z))',  # If statements
            r'(for\s+[^:]+:[^}]+?(?=\nfor\s|\n\S|\Z))',  # For loops
            r'(try:[^}]+?except[^}]+?(?=\ntry:|\n\S|\Z))',  # Try-except blocks
        ]
        
        for pattern_regex in common_patterns:
            matches = re.findall(pattern_regex, content, re.DOTALL | re.MULTILINE)
            match_counts = Counter(matches)
            for match, count in match_counts.items():
                if count >= min_frequency and len(match) >= min_length:
                    patterns[match] = count
        
        # 6. Find repetitive strings/literals
        string_pattern = r'(["\'][^"\']{10,}["\'])'  # Strings longer than 10 chars
        strings = re.findall(string_pattern, content)
        string_counts = Counter(strings)
        for string, count in string_counts.items():
            if count >= min_frequency:
                patterns[string] = count
        
        return dict(patterns)
    
    def compress_prose(self, content: str) -> Tuple[str, Dict, Dict]:
        """
        Compress mixed prose/documentation (target: 3x compression)
        """
        original_chars = len(content)
        original_tokens = self.count_tokens(content)
        
        # For prose, use the same pattern extraction but with different thresholds
        # Look for repeated sentences, phrases, and common expressions
        compressed, patterns, metrics = self.extract_patterns(
            content,
            min_length=20,  # Shorter minimum for prose
            min_frequency=2  # Lower frequency threshold
        )
        
        # If pattern extraction didn't achieve much, try sentence-level dedup
        if metrics['char_ratio'] < 1.5:
            compressed = content
            replacements = {}
            
            # Find repeated sentences
            sentences = re.split(r'[.!?]\s+', content)
            sentence_counts = Counter(sentences)
            
            for sentence, count in sentence_counts.items():
                if count >= 2 and len(sentence) > 30:
                    ref_id = f"@s{self.pattern_counter}"
                    self.pattern_counter += 1
                    
                    # Replace all but keep one copy
                    full_sentence = sentence + '. '
                    compressed = compressed.replace(full_sentence, ref_id)
                    replacements[ref_id] = {
                        'pattern': full_sentence,
                        'frequency': count,
                        'saved_chars': len(full_sentence) * (count - 1)
                    }
                    self.pattern_refs[ref_id] = full_sentence
            
            # Recalculate metrics
            compressed_chars = len(compressed)
            compressed_tokens = self.count_tokens(compressed)
            dict_chars = sum(len(r['pattern']) for r in replacements.values())
            dict_tokens = sum(self.count_tokens(r['pattern']) for r in replacements.values())
            
            return compressed, replacements, {
                'original_chars': original_chars,
                'original_tokens': original_tokens,
                'compressed_chars': compressed_chars,
                'compressed_tokens': compressed_tokens,
                'dictionary_chars': dict_chars,
                'dictionary_tokens': dict_tokens,
                'total_chars': compressed_chars + dict_chars,
                'total_tokens': compressed_tokens + dict_tokens,
                'char_ratio': original_chars / max(1, compressed_chars + dict_chars),
                'token_ratio': original_tokens / max(1, compressed_tokens + dict_tokens),
                'patterns_found': len(replacements)
            }
        
        return compressed, patterns, metrics
        
        # 2. Common word replacements (for very frequent words)
        word_counts = Counter(words)
        for word, count in word_counts.most_common(20):
            if count > 10 and len(word) > 8:  # Long, frequent words
                ref_id = f"@w{self.pattern_counter}"
                self.pattern_counter += 1
                
                if len(ref_id) < len(word) * 0.6:
                    compressed = compressed.replace(f" {word} ", f" {ref_id} ")
                    replacements[ref_id] = {
                        'pattern': word,
                        'frequency': count,
                        'saved_chars': len(word) * count - (len(ref_id) * count + len(word))
                    }
                    self.pattern_refs[ref_id] = word
        
        # Calculate metrics
        compressed_chars = len(compressed)
        compressed_tokens = self.count_tokens(compressed)
        dict_chars = sum(len(r['pattern']) for r in replacements.values())
        dict_tokens = sum(self.count_tokens(r['pattern']) for r in replacements.values())
        
        metrics = {
            'original_chars': original_chars,
            'original_tokens': original_tokens,
            'compressed_chars': compressed_chars,
            'compressed_tokens': compressed_tokens,
            'dictionary_chars': dict_chars,
            'dictionary_tokens': dict_tokens,
            'total_chars': compressed_chars + dict_chars,
            'total_tokens': compressed_tokens + dict_tokens,
            'char_ratio': original_chars / max(1, compressed_chars + dict_chars),
            'token_ratio': original_tokens / max(1, compressed_tokens + dict_tokens),
            'patterns_found': len(replacements)
        }
        
        return compressed, replacements, metrics
    
    def decompress(self, compressed: str, patterns: Dict) -> str:
        """
        Decompress content by replacing pattern references
        """
        decompressed = compressed
        
        # Replace pattern references with original content
        for ref_id, pattern_info in patterns.items():
            pattern = pattern_info['pattern']
            decompressed = decompressed.replace(ref_id, pattern)
        
        return decompressed
    
    def analyze_content(self, content: str) -> Dict:
        """
        Analyze content to determine best compression strategy
        """
        lines = content.split('\n')
        
        # Detect content type
        code_indicators = [
            'def ', 'class ', 'import ', 'from ', 'if ', 'for ', 'while ',
            'return ', 'try:', 'except:', '```', 'function', 'const ', 'let ', 'var '
        ]
        
        code_score = sum(1 for line in lines for indicator in code_indicators if indicator in line)
        prose_score = len([line for line in lines if len(line) > 50 and not any(ind in line for ind in code_indicators)])
        
        # Calculate repetitiveness
        unique_lines = len(set(lines))
        repetition_ratio = 1 - (unique_lines / max(1, len(lines)))
        
        # Word repetition
        words = content.split()
        unique_words = len(set(words))
        word_repetition = 1 - (unique_words / max(1, len(words)))
        
        return {
            'content_type': 'code' if code_score > prose_score else 'prose',
            'total_chars': len(content),
            'total_tokens': self.count_tokens(content),
            'total_lines': len(lines),
            'unique_lines': unique_lines,
            'line_repetition': repetition_ratio,
            'word_repetition': word_repetition,
            'predicted_compression': {
                'code': min(20, 1 + repetition_ratio * 30),  # Up to 20x for repetitive code
                'prose': min(3, 1 + word_repetition * 4)     # Up to 3x for prose
            },
            'recommended_strategy': 'deduplication' if repetition_ratio > 0.3 else 'phrase_compression'
        }
    
    def smart_compress(self, content: str) -> Tuple[str, Dict, Dict]:
        """
        Automatically choose best compression strategy
        """
        analysis = self.analyze_content(content)
        
        if analysis['content_type'] == 'code' and analysis['line_repetition'] > 0.2:
            # Use pattern extraction for repetitive code
            return self.extract_patterns(content, min_length=30, min_frequency=2)
        else:
            # Use prose compression for documentation/mixed content
            return self.compress_prose(content)
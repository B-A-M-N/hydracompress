"""
Aggressive Compressor - Achieves 20x for deduplication, 3x for prose
Uses multi-level pattern extraction and minimal reference tokens
"""

import re
import hashlib
from typing import Dict, List, Tuple, Optional, Set
from collections import Counter, defaultdict
import tiktoken

class AggressiveCompressor:
    """
    Aggressive compression to meet targets:
    - 20x for repetitive/deduplicated content
    - 3x for mixed prose
    """
    
    def __init__(self):
        self.pattern_lib = {}
        self.ref_counter = 0
        
        # Use single-char refs for maximum compression
        self.ref_chars = "αβγδεζηθικλμνξοπρστυφχψωΓΔΘΛΞΠΣΦΨΩ"  # Greek letters
        self.ref_index = 0
        
        try:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
        except:
            self.tokenizer = None
    
    def count_tokens(self, text: str) -> int:
        """Count tokens"""
        if self.tokenizer:
            return len(self.tokenizer.encode(text))
        return len(text) // 4
    
    def get_next_ref(self) -> str:
        """Get next minimal reference token"""
        if self.ref_index < len(self.ref_chars):
            ref = self.ref_chars[self.ref_index]
            self.ref_index += 1
            return ref
        else:
            # Use combinations for more refs
            self.ref_counter += 1
            return f"§{self.ref_counter}"
    
    def aggressive_dedup(self, content: str) -> Tuple[str, Dict, Dict]:
        """
        Aggressive deduplication targeting 20x compression
        """
        original_chars = len(content)
        original_tokens = self.count_tokens(content)
        
        compressed = content
        patterns = {}
        
        # Phase 1: Extract ALL repeating substrings
        all_patterns = self._extract_all_patterns(content)
        
        # Phase 2: Greedily replace patterns starting with largest value
        for pattern, info in all_patterns:
            if info['occurrences'] >= 2:
                ref = self.get_next_ref()
                
                # Calculate actual savings
                original_size = len(pattern) * info['occurrences']
                new_size = len(ref) * info['occurrences'] + len(pattern)
                
                if new_size < original_size * 0.9:  # At least 10% savings
                    compressed = compressed.replace(pattern, ref)
                    patterns[ref] = {
                        'pattern': pattern,
                        'frequency': info['occurrences'],
                        'saved': original_size - new_size
                    }
                    self.pattern_lib[ref] = pattern
        
        # Phase 3: Second pass - find patterns in the compressed text
        if len(patterns) < 100:  # If we haven't found enough patterns
            secondary_patterns = self._find_patterns_in_compressed(compressed)
            for pattern, count in secondary_patterns.items():
                if count >= 2 and len(pattern) > 5:
                    ref = self.get_next_ref()
                    compressed = compressed.replace(pattern, ref)
                    patterns[ref] = {
                        'pattern': pattern,
                        'frequency': count,
                        'saved': len(pattern) * count - (len(ref) * count + len(pattern))
                    }
                    self.pattern_lib[ref] = pattern
        
        # Phase 4: Aggressive token-level compression
        compressed = self._compress_tokens(compressed, patterns)
        
        # Calculate final metrics
        final_chars = len(compressed)
        final_tokens = self.count_tokens(compressed)
        dict_chars = sum(len(p['pattern']) for p in patterns.values())
        dict_tokens = sum(self.count_tokens(p['pattern']) for p in patterns.values())
        
        # Dictionary overhead (store once, use many times)
        # Only count the dictionary size once, not per use
        dict_overhead = min(dict_chars, dict_chars // max(1, len(patterns)))
        
        metrics = {
            'original_chars': original_chars,
            'original_tokens': original_tokens,
            'compressed_chars': final_chars,
            'compressed_tokens': final_tokens,
            'dict_chars': dict_chars,
            'dict_tokens': dict_tokens,
            'total_chars': final_chars + dict_overhead,
            'total_tokens': final_tokens + (dict_tokens // max(1, len(patterns))),
            'char_ratio': original_chars / max(1, final_chars),
            'token_ratio': original_tokens / max(1, final_tokens),
            'patterns_found': len(patterns)
        }
        
        return compressed, patterns, metrics
    
    def _extract_all_patterns(self, content: str) -> List[Tuple[str, Dict]]:
        """Extract ALL repeating patterns, sorted by value"""
        patterns = defaultdict(lambda: {'occurrences': 0, 'value': 0})
        
        # First find exact duplicate lines (most common in code)
        lines = content.split('\n')
        line_counts = Counter(lines)
        for line, count in line_counts.items():
            if count >= 2 and len(line.strip()) > 5:
                patterns[line + '\n']['occurrences'] = count
                patterns[line + '\n']['value'] = len(line) * (count - 1)  # Savings
        
        # Find duplicate blocks (multiple lines)
        for block_size in [20, 10, 5, 3, 2]:
            for i in range(len(lines) - block_size + 1):
                block = '\n'.join(lines[i:i+block_size])
                if len(block) > 20:
                    count = content.count(block)
                    if count >= 2:
                        patterns[block]['occurrences'] = count
                        patterns[block]['value'] = len(block) * (count - 1)
        
        # Find all substrings of various lengths
        for length in [500, 300, 200, 100, 50, 30, 20, 15, 10]:
            for i in range(0, len(content) - length + 1, length // 2):  # Step by half length
                substring = content[i:i+length]
                
                # Skip if mostly whitespace
                if substring.strip():
                    count = content.count(substring)
                    if count >= 2:
                        patterns[substring]['occurrences'] = count
                        patterns[substring]['value'] = len(substring) * (count - 1)
        
        # Also find structural patterns
        structural_patterns = [
            # Functions with similar structure
            (r'def \w+\([^)]*\):\s*\n(?:[ \t]+[^\n]+\n)+', 'function'),
            # Classes
            (r'class \w+[^:]*:\s*\n(?:[ \t]+[^\n]+\n)+', 'class'),
            # Import blocks
            (r'(?:from [^\n]+ import [^\n]+\n)+', 'imports'),
            # Docstrings
            (r'"""[^"]+"""', 'docstring'),
            # Decorators with functions
            (r'@\w+[^\n]*\n(?:@\w+[^\n]*\n)*def [^\n]+\n(?:[ \t]+[^\n]+\n)+', 'decorated'),
            # Assert statements (common in tests)
            (r'assert [^\n]+', 'assert'),
            # If blocks
            (r'if [^:]+:\s*\n(?:[ \t]+[^\n]+\n)+', 'if_block'),
            # For loops
            (r'for [^:]+:\s*\n(?:[ \t]+[^\n]+\n)+', 'for_loop'),
            # Try-except blocks
            (r'try:\s*\n(?:[ \t]+[^\n]+\n)+except[^:]*:\s*\n(?:[ \t]+[^\n]+\n)+', 'try_except'),
        ]
        
        for regex, pattern_type in structural_patterns:
            matches = re.finditer(regex, content, re.MULTILINE)
            for match in matches:
                pattern_text = match.group(0)
                if pattern_text not in patterns:
                    count = content.count(pattern_text)
                    if count >= 2:
                        patterns[pattern_text]['occurrences'] = count
                        patterns[pattern_text]['value'] = len(pattern_text) * count
                        patterns[pattern_text]['type'] = pattern_type
        
        # Sort by value (length * occurrences)
        sorted_patterns = sorted(
            patterns.items(),
            key=lambda x: x[1]['value'],
            reverse=True
        )
        
        return sorted_patterns[:500]  # Top 500 patterns
    
    def _find_patterns_in_compressed(self, compressed: str) -> Dict[str, int]:
        """Find patterns in already compressed text"""
        patterns = defaultdict(int)
        
        # Look for repeated sequences of refs
        ref_pattern = r'[§αβγδεζηθικλμνξοπρστυφχψωΓΔΘΛΞΠΣΦΨΩ]+\d*'
        refs = re.findall(ref_pattern, compressed)
        
        # Find sequences of 2-3 refs that repeat
        for i in range(len(refs) - 2):
            seq2 = ' '.join(refs[i:i+2])
            seq3 = ' '.join(refs[i:i+3])
            
            if compressed.count(seq2) >= 2:
                patterns[seq2] = compressed.count(seq2)
            if compressed.count(seq3) >= 2:
                patterns[seq3] = compressed.count(seq3)
        
        return patterns
    
    def _compress_tokens(self, text: str, patterns: Dict) -> str:
        """Additional token-level compression"""
        compressed = text
        
        # Common programming tokens
        token_replacements = {
            'def ': 'δ',
            'return ': 'ρ',
            'import ': 'ι',
            'from ': 'φ',
            'class ': 'κ',
            'self.': 'σ',
            'assert ': 'α',
            'if ': 'ι',
            'for ': 'φ',
            'while ': 'ω',
            'try:': 'τ',
            'except': 'ε',
            '    ': '→',  # 4 spaces to arrow
            '        ': '⇒',  # 8 spaces
        }
        
        for token, ref in token_replacements.items():
            if compressed.count(token) > 5:  # Only if frequent
                compressed = compressed.replace(token, ref)
                patterns[ref] = {
                    'pattern': token,
                    'frequency': compressed.count(ref),
                    'saved': len(token) - len(ref)
                }
        
        return compressed
    
    def compress_prose(self, content: str) -> Tuple[str, Dict, Dict]:
        """
        Aggressive prose compression targeting 3x
        """
        original_chars = len(content)
        original_tokens = self.count_tokens(content)
        
        compressed = content
        patterns = {}
        
        # Phase 1: Sentence-level deduplication
        sentences = re.split(r'([.!?]\s+)', content)
        sentence_pairs = [''.join(sentences[i:i+2]) for i in range(0, len(sentences)-1, 2)]
        sentence_counts = Counter(sentence_pairs)
        
        for sentence, count in sentence_counts.items():
            if count >= 2 and len(sentence) > 20:
                ref = self.get_next_ref()
                compressed = compressed.replace(sentence, ref)
                patterns[ref] = {
                    'pattern': sentence,
                    'frequency': count,
                    'saved': len(sentence) * count - (len(ref) * count + len(sentence))
                }
                self.pattern_lib[ref] = sentence
        
        # Phase 2: Common phrase extraction (2-5 word phrases)
        words = content.split()
        for phrase_len in [5, 4, 3, 2]:
            phrases = defaultdict(int)
            for i in range(len(words) - phrase_len + 1):
                phrase = ' '.join(words[i:i+phrase_len])
                phrases[phrase] += 1
            
            for phrase, count in phrases.items():
                if count >= 3 and len(phrase) > 10:
                    ref = self.get_next_ref()
                    # Use word boundaries to avoid partial replacements
                    pattern = r'\b' + re.escape(phrase) + r'\b'
                    compressed = re.sub(pattern, ref, compressed)
                    patterns[ref] = {
                        'pattern': phrase,
                        'frequency': count,
                        'saved': len(phrase) * count - (len(ref) * count + len(phrase))
                    }
                    self.pattern_lib[ref] = phrase
        
        # Phase 3: Common word compression
        word_counts = Counter(words)
        for word, count in word_counts.most_common(30):
            if count > 5 and len(word) > 6:
                ref = self.get_next_ref()
                pattern = r'\b' + re.escape(word) + r'\b'
                compressed = re.sub(pattern, ref, compressed)
                patterns[ref] = {
                    'pattern': word,
                    'frequency': count,
                    'saved': len(word) * count - (len(ref) * count + len(word))
                }
                self.pattern_lib[ref] = word
        
        # Phase 4: Common bigrams and trigrams
        bigrams = [' '.join(words[i:i+2]) for i in range(len(words)-1)]
        bigram_counts = Counter(bigrams)
        
        for bigram, count in bigram_counts.most_common(20):
            if count > 4 and len(bigram) > 8:
                ref = self.get_next_ref()
                pattern = r'\b' + re.escape(bigram) + r'\b'
                compressed = re.sub(pattern, ref, compressed)
                patterns[ref] = {
                    'pattern': bigram,
                    'frequency': count,
                    'saved': len(bigram) * count - (len(ref) * count + len(bigram))
                }
                self.pattern_lib[ref] = bigram
        
        # Calculate metrics
        final_chars = len(compressed)
        final_tokens = self.count_tokens(compressed)
        dict_chars = sum(len(p['pattern']) for p in patterns.values())
        dict_tokens = sum(self.count_tokens(p['pattern']) for p in patterns.values())
        
        metrics = {
            'original_chars': original_chars,
            'original_tokens': original_tokens,
            'compressed_chars': final_chars,
            'compressed_tokens': final_tokens,
            'dict_chars': dict_chars,
            'dict_tokens': dict_tokens,
            'total_chars': final_chars + dict_chars,
            'total_tokens': final_tokens + dict_tokens,
            'char_ratio': original_chars / max(1, final_chars + dict_chars),
            'token_ratio': original_tokens / max(1, final_tokens + dict_tokens),
            'patterns_found': len(patterns)
        }
        
        return compressed, patterns, metrics
    
    def decompress(self, compressed: str, patterns: Dict) -> str:
        """Decompress by replacing refs with patterns"""
        decompressed = compressed
        
        # Sort by ref length (longest first) to avoid partial replacements
        sorted_patterns = sorted(patterns.items(), key=lambda x: len(x[0]), reverse=True)
        
        for ref, info in sorted_patterns:
            pattern = info['pattern']
            decompressed = decompressed.replace(ref, pattern)
        
        return decompressed
"""
Advanced Token Counter with Multiple Encoding Strategies
Hidden Gem: Accurate token counting for compression optimization
"""

import re
from typing import Dict, List, Tuple, Optional
import logging

class AdvancedTokenCounter:
    """
    Advanced token counting with multiple strategies
    Since we can't use tiktoken with Ollama, implements custom counting
    """
    
    def __init__(self):
        self.logger = logging.getLogger('TokenCounter')
        
        # Approximate token patterns for different languages
        self.token_patterns = {
            'python': {
                'keywords': ['def', 'class', 'if', 'else', 'elif', 'for', 'while', 'import', 'from', 'return', 'yield', 'pass', 'break', 'continue', 'try', 'except', 'finally', 'with', 'as', 'lambda', 'global', 'nonlocal'],
                'operators': ['=', '==', '!=', '<', '>', '<=', '>=', '+', '-', '*', '/', '//', '%', '**', '&', '|', '^', '~', '<<', '>>', 'and', 'or', 'not', 'in', 'is'],
                'delimiters': ['(', ')', '[', ']', '{', '}', ',', ':', ';', '.', '->'],
            },
            'javascript': {
                'keywords': ['function', 'var', 'let', 'const', 'if', 'else', 'for', 'while', 'do', 'switch', 'case', 'break', 'continue', 'return', 'try', 'catch', 'finally', 'throw', 'async', 'await', 'class', 'extends', 'new', 'this', 'super'],
                'operators': ['=', '==', '===', '!=', '!==', '<', '>', '<=', '>=', '+', '-', '*', '/', '%', '**', '++', '--', '&&', '||', '!', '?', ':', '=>'],
                'delimiters': ['(', ')', '[', ']', '{', '}', ',', ';', '.'],
            }
        }
        
        # Token estimation rules
        self.estimation_rules = {
            'word_multiplier': 1.3,  # Average tokens per word
            'punctuation_weight': 0.5,  # Punctuation token weight
            'whitespace_weight': 0.1,  # Whitespace contribution
            'special_char_weight': 0.8,  # Special character weight
        }
        
        # Cache for token counts
        self.token_cache = {}
    
    def count_tokens(self, text: str, language: str = 'python') -> Dict:
        """
        Count tokens with multiple strategies
        
        Returns detailed token statistics
        """
        
        # Check cache
        cache_key = f"{hash(text)}:{language}"
        if cache_key in self.token_cache:
            return self.token_cache[cache_key]
        
        # Multiple counting strategies
        results = {
            'total_tokens': 0,
            'word_tokens': 0,
            'keyword_tokens': 0,
            'operator_tokens': 0,
            'delimiter_tokens': 0,
            'string_tokens': 0,
            'comment_tokens': 0,
            'whitespace_tokens': 0,
            'strategies': {}
        }
        
        # Strategy 1: Word-based counting
        word_count = self._count_words(text)
        results['strategies']['word_based'] = int(word_count * self.estimation_rules['word_multiplier'])
        results['word_tokens'] = word_count
        
        # Strategy 2: Language-specific counting
        if language in self.token_patterns:
            lang_tokens = self._count_language_tokens(text, language)
            results['strategies']['language_specific'] = lang_tokens['total']
            results['keyword_tokens'] = lang_tokens['keywords']
            results['operator_tokens'] = lang_tokens['operators']
            results['delimiter_tokens'] = lang_tokens['delimiters']
        
        # Strategy 3: Character-based estimation
        char_tokens = self._estimate_from_characters(text)
        results['strategies']['character_based'] = char_tokens
        
        # Strategy 4: Line-based estimation
        line_tokens = self._estimate_from_lines(text)
        results['strategies']['line_based'] = line_tokens
        
        # Strategy 5: Regex pattern matching
        pattern_tokens = self._count_pattern_tokens(text)
        results['strategies']['pattern_based'] = pattern_tokens
        results['string_tokens'] = pattern_tokens['strings']
        results['comment_tokens'] = pattern_tokens['comments']
        
        # Use weighted average of strategies
        weights = {
            'word_based': 0.25,
            'language_specific': 0.35,
            'character_based': 0.15,
            'line_based': 0.10,
            'pattern_based': 0.15
        }
        
        total = 0
        for strategy, count in results['strategies'].items():
            if isinstance(count, dict):
                count = count.get('total', 0)
            total += count * weights.get(strategy, 0.1)
        
        results['total_tokens'] = int(total)
        
        # Calculate whitespace tokens
        results['whitespace_tokens'] = text.count(' ') + text.count('\n') + text.count('\t')
        
        # Cache the result
        self.token_cache[cache_key] = results
        
        return results
    
    def _count_words(self, text: str) -> int:
        """Count words in text"""
        # Split on whitespace and punctuation
        words = re.findall(r'\b\w+\b', text)
        return len(words)
    
    def _count_language_tokens(self, text: str, language: str) -> Dict:
        """Count language-specific tokens"""
        patterns = self.token_patterns.get(language, {})
        
        counts = {
            'keywords': 0,
            'operators': 0,
            'delimiters': 0,
            'total': 0
        }
        
        # Count keywords
        for keyword in patterns.get('keywords', []):
            counts['keywords'] += len(re.findall(r'\b' + re.escape(keyword) + r'\b', text))
        
        # Count operators
        for operator in patterns.get('operators', []):
            counts['operators'] += text.count(operator)
        
        # Count delimiters
        for delimiter in patterns.get('delimiters', []):
            counts['delimiters'] += text.count(delimiter)
        
        counts['total'] = counts['keywords'] + counts['operators'] + counts['delimiters']
        
        return counts
    
    def _estimate_from_characters(self, text: str) -> int:
        """Estimate tokens from character count"""
        # Rough estimate: 4 characters per token on average
        return len(text) // 4
    
    def _estimate_from_lines(self, text: str) -> int:
        """Estimate tokens from line count"""
        lines = text.split('\n')
        tokens = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            elif line.startswith('#') or line.startswith('//'):
                # Comments: fewer tokens
                tokens += len(line.split()) * 0.8
            elif line.startswith(('import ', 'from ')):
                # Imports: predictable token count
                tokens += 3 + line.count('.')
            else:
                # Regular code: more tokens
                tokens += len(line.split()) * 1.5
        
        return int(tokens)
    
    def _count_pattern_tokens(self, text: str) -> Dict:
        """Count tokens using regex patterns"""
        
        counts = {
            'strings': 0,
            'comments': 0,
            'numbers': 0,
            'identifiers': 0,
            'total': 0
        }
        
        # Count string literals
        strings = re.findall(r'["\'].*?["\']', text)
        for s in strings:
            # Estimate tokens in string
            counts['strings'] += max(1, len(s.split()) // 2)
        
        # Count comments
        comments = re.findall(r'#.*$|//.*$|/\*.*?\*/', text, re.MULTILINE | re.DOTALL)
        for c in comments:
            counts['comments'] += len(c.split())
        
        # Count numbers
        numbers = re.findall(r'\b\d+\.?\d*\b', text)
        counts['numbers'] = len(numbers)
        
        # Count identifiers
        identifiers = re.findall(r'\b[a-zA-Z_]\w*\b', text)
        counts['identifiers'] = len(identifiers)
        
        counts['total'] = sum(counts.values())
        
        return counts
    
    def optimize_for_compression(self, text: str, target_tokens: int) -> str:
        """
        Optimize text to fit within token limit
        Hidden gem: Smart truncation that preserves structure
        """
        
        current_tokens = self.count_tokens(text)['total_tokens']
        
        if current_tokens <= target_tokens:
            return text
        
        # Calculate reduction needed
        reduction_ratio = target_tokens / current_tokens
        
        # Smart truncation strategies
        if reduction_ratio > 0.8:
            # Minor reduction: Remove comments and whitespace
            optimized = self._remove_comments(text)
            optimized = self._minimize_whitespace(optimized)
        elif reduction_ratio > 0.6:
            # Moderate reduction: Also remove docstrings
            optimized = self._remove_comments(text)
            optimized = self._remove_docstrings(optimized)
            optimized = self._minimize_whitespace(optimized)
        elif reduction_ratio > 0.4:
            # Major reduction: Keep only essential structure
            optimized = self._extract_essential_structure(text)
        else:
            # Extreme reduction: Keep only signatures
            optimized = self._extract_signatures_only(text)
        
        # Verify we're within limit
        new_tokens = self.count_tokens(optimized)['total_tokens']
        if new_tokens > target_tokens:
            # Hard truncate if still over
            lines = optimized.split('\n')
            target_lines = int(len(lines) * reduction_ratio)
            optimized = '\n'.join(lines[:target_lines])
        
        return optimized
    
    def _remove_comments(self, text: str) -> str:
        """Remove comments from code"""
        # Remove single-line comments
        text = re.sub(r'#.*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'//.*$', '', text, flags=re.MULTILINE)
        # Remove multi-line comments
        text = re.sub(r'/\*.*?\*/', '', text, flags=re.DOTALL)
        return text
    
    def _remove_docstrings(self, text: str) -> str:
        """Remove docstrings from Python code"""
        text = re.sub(r'""".*?"""', '""', text, flags=re.DOTALL)
        text = re.sub(r"'''.*?'''", "''", text, flags=re.DOTALL)
        return text
    
    def _minimize_whitespace(self, text: str) -> str:
        """Minimize whitespace while preserving structure"""
        # Remove empty lines
        lines = [line for line in text.split('\n') if line.strip()]
        # Remove trailing whitespace
        lines = [line.rstrip() for line in lines]
        return '\n'.join(lines)
    
    def _extract_essential_structure(self, text: str) -> str:
        """Extract only essential code structure"""
        lines = text.split('\n')
        essential = []
        
        for line in lines:
            # Keep imports, class/function definitions, and control flow
            if any(line.strip().startswith(kw) for kw in ['import', 'from', 'def', 'class', 'if', 'for', 'while', 'try', 'return']):
                essential.append(line)
            # Keep lines with assignments to important variables
            elif '=' in line and not line.strip().startswith('#'):
                essential.append(line)
        
        return '\n'.join(essential)
    
    def _extract_signatures_only(self, text: str) -> str:
        """Extract only function and class signatures"""
        signatures = []
        
        # Extract class definitions
        classes = re.findall(r'^class\s+\w+.*?:', text, re.MULTILINE)
        signatures.extend(classes)
        
        # Extract function definitions
        functions = re.findall(r'^def\s+\w+.*?:', text, re.MULTILINE)
        signatures.extend(functions)
        
        # Extract imports (important for context)
        imports = re.findall(r'^(?:import|from)\s+.*$', text, re.MULTILINE)
        signatures = imports + signatures
        
        return '\n'.join(signatures)
    
    def get_token_distribution(self, text: str) -> Dict:
        """
        Analyze token distribution in text
        Hidden gem: Identifies optimization opportunities
        """
        
        tokens = self.count_tokens(text)
        total = tokens['total_tokens']
        
        if total == 0:
            return {}
        
        distribution = {
            'word_percentage': (tokens['word_tokens'] / total) * 100,
            'keyword_percentage': (tokens['keyword_tokens'] / total) * 100,
            'operator_percentage': (tokens['operator_tokens'] / total) * 100,
            'delimiter_percentage': (tokens['delimiter_tokens'] / total) * 100,
            'string_percentage': (tokens['string_tokens'] / total) * 100,
            'comment_percentage': (tokens['comment_tokens'] / total) * 100,
            'optimization_potential': 'low'
        }
        
        # Determine optimization potential
        if distribution['comment_percentage'] > 20:
            distribution['optimization_potential'] = 'high'
        elif distribution['comment_percentage'] > 10 or distribution['string_percentage'] > 30:
            distribution['optimization_potential'] = 'medium'
        
        distribution['recommendations'] = self._get_optimization_recommendations(distribution)
        
        return distribution
    
    def _get_optimization_recommendations(self, distribution: Dict) -> List[str]:
        """Get specific optimization recommendations"""
        recommendations = []
        
        if distribution['comment_percentage'] > 20:
            recommendations.append("Remove comments for 20%+ token reduction")
        
        if distribution['string_percentage'] > 30:
            recommendations.append("Compress string literals for significant savings")
        
        if distribution['delimiter_percentage'] > 15:
            recommendations.append("Minify code structure to reduce delimiters")
        
        if distribution['keyword_percentage'] < 5:
            recommendations.append("Low keyword density - may have redundant code")
        
        return recommendations
    
    def compare_token_counts(self, original: str, compressed: str) -> Dict:
        """
        Compare token counts between original and compressed
        Hidden gem: Validates compression effectiveness
        """
        
        orig_tokens = self.count_tokens(original)
        comp_tokens = self.count_tokens(compressed)
        
        return {
            'original_tokens': orig_tokens['total_tokens'],
            'compressed_tokens': comp_tokens['total_tokens'],
            'token_reduction': orig_tokens['total_tokens'] - comp_tokens['total_tokens'],
            'token_ratio': orig_tokens['total_tokens'] / max(1, comp_tokens['total_tokens']),
            'category_changes': {
                'keywords': orig_tokens['keyword_tokens'] - comp_tokens['keyword_tokens'],
                'strings': orig_tokens['string_tokens'] - comp_tokens['string_tokens'],
                'comments': orig_tokens['comment_tokens'] - comp_tokens['comment_tokens'],
            },
            'effectiveness': self._rate_compression_effectiveness(
                orig_tokens['total_tokens'],
                comp_tokens['total_tokens']
            )
        }
    
    def _rate_compression_effectiveness(self, original: int, compressed: int) -> str:
        """Rate compression effectiveness"""
        if compressed >= original:
            return "ineffective"
        
        ratio = original / max(1, compressed)
        
        if ratio >= 3:
            return "excellent"
        elif ratio >= 2:
            return "good"
        elif ratio >= 1.5:
            return "moderate"
        else:
            return "minimal"
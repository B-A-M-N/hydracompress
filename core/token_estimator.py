#!/usr/bin/env python3
"""
Accurate Token Estimation for HydraCompress
Uses empirical data and model-specific tokenization rules
"""

import re
from typing import Dict, Tuple, List
from collections import Counter

class TokenEstimator:
    """
    Accurate token estimation for different LLM models
    """
    
    def __init__(self, model_type: str = "gpt-4"):
        """
        Initialize with model-specific parameters
        
        Common ratios (chars per token):
        - GPT-4/Claude: ~4 chars/token for code, ~3.5 for prose
        - GPT-3.5: ~4.2 chars/token for code
        - Llama: ~3.8 chars/token for code
        """
        self.model_configs = {
            'gpt-4': {
                'code_ratio': 4.0,
                'prose_ratio': 3.5,
                'comment_ratio': 3.7,
                'whitespace_weight': 0.5,  # Whitespace counts less
                'special_tokens': 10  # Reserved for system tokens
            },
            'claude': {
                'code_ratio': 4.0,
                'prose_ratio': 3.5,
                'comment_ratio': 3.7,
                'whitespace_weight': 0.5,
                'special_tokens': 10
            },
            'gpt-3.5': {
                'code_ratio': 4.2,
                'prose_ratio': 3.8,
                'comment_ratio': 4.0,
                'whitespace_weight': 0.6,
                'special_tokens': 8
            },
            'llama': {
                'code_ratio': 3.8,
                'prose_ratio': 3.3,
                'comment_ratio': 3.5,
                'whitespace_weight': 0.4,
                'special_tokens': 5
            },
            'default': {
                'code_ratio': 4.0,
                'prose_ratio': 3.5,
                'comment_ratio': 3.7,
                'whitespace_weight': 0.5,
                'special_tokens': 10
            }
        }
        
        self.config = self.model_configs.get(model_type.lower(), self.model_configs['default'])
        self.model_type = model_type
    
    def estimate_tokens(self, content: str, content_type: str = "auto") -> Dict[str, any]:
        """
        Estimate token count for given content
        
        Args:
            content: The text content to estimate
            content_type: "code", "prose", "mixed", or "auto"
        
        Returns:
            Dictionary with token estimates and breakdown
        """
        if not content:
            return {
                'total_tokens': 0,
                'content_tokens': 0,
                'special_tokens': 0,
                'breakdown': {}
            }
        
        # Auto-detect content type
        if content_type == "auto":
            content_type = self._detect_content_type(content)
        
        # Analyze content composition
        composition = self._analyze_composition(content)
        
        # Calculate tokens for each component
        tokens = 0
        breakdown = {}
        
        # Code tokens
        if composition['code_chars'] > 0:
            code_tokens = composition['code_chars'] / self.config['code_ratio']
            tokens += code_tokens
            breakdown['code'] = int(code_tokens)
        
        # Comment tokens
        if composition['comment_chars'] > 0:
            comment_tokens = composition['comment_chars'] / self.config['comment_ratio']
            tokens += comment_tokens
            breakdown['comments'] = int(comment_tokens)
        
        # Prose/documentation tokens
        if composition['prose_chars'] > 0:
            prose_tokens = composition['prose_chars'] / self.config['prose_ratio']
            tokens += prose_tokens
            breakdown['prose'] = int(prose_tokens)
        
        # Whitespace (counts less)
        if composition['whitespace_chars'] > 0:
            ws_tokens = (composition['whitespace_chars'] / self.config['code_ratio']) * self.config['whitespace_weight']
            tokens += ws_tokens
            breakdown['whitespace'] = int(ws_tokens)
        
        # Add special tokens
        total_tokens = int(tokens) + self.config['special_tokens']
        
        return {
            'total_tokens': total_tokens,
            'content_tokens': int(tokens),
            'special_tokens': self.config['special_tokens'],
            'breakdown': breakdown,
            'content_type': content_type,
            'char_count': len(content),
            'effective_ratio': len(content) / max(1, total_tokens)
        }
    
    def _detect_content_type(self, content: str) -> str:
        """
        Detect whether content is primarily code or prose
        """
        # Count code indicators
        code_indicators = [
            r'\bdef\s+\w+',
            r'\bclass\s+\w+',
            r'\bimport\s+\w+',
            r'\bif\s+.*:',
            r'\bfor\s+\w+\s+in\s+',
            r'\breturn\s+',
            r'[{}\[\]();]',
            r'==|!=|<=|>=',
            r'\w+\(\)',
            r'self\.'
        ]
        
        code_score = sum(len(re.findall(pattern, content)) for pattern in code_indicators)
        
        # Count prose indicators
        prose_indicators = [
            r'\. [A-Z]',  # Sentence starts
            r'[.!?]\s',   # Sentence endings
            r'\b(the|and|or|but|with|from|this|that|these|those)\b',
            r'[A-Z][a-z]+\s+[a-z]+\s+[a-z]+',  # Natural language patterns
        ]
        
        prose_score = sum(len(re.findall(pattern, content, re.IGNORECASE)) for pattern in prose_indicators)
        
        # Determine type
        total_score = code_score + prose_score
        if total_score == 0:
            return "mixed"
        
        code_ratio = code_score / total_score
        if code_ratio > 0.7:
            return "code"
        elif code_ratio < 0.3:
            return "prose"
        else:
            return "mixed"
    
    def _analyze_composition(self, content: str) -> Dict[str, int]:
        """
        Analyze the composition of content
        """
        lines = content.split('\n')
        
        code_chars = 0
        comment_chars = 0
        prose_chars = 0
        whitespace_chars = 0
        
        in_docstring = False
        docstring_delim = None
        
        for line in lines:
            stripped = line.strip()
            
            # Track docstrings
            if '"""' in line or "'''" in line:
                if not in_docstring:
                    in_docstring = True
                    docstring_delim = '"""' if '"""' in line else "'''"
                    prose_chars += len(line)
                elif docstring_delim in line:
                    in_docstring = False
                    prose_chars += len(line)
                else:
                    prose_chars += len(line)
                continue
            
            if in_docstring:
                prose_chars += len(line)
                continue
            
            # Count whitespace
            whitespace_chars += len(line) - len(line.lstrip())
            
            # Comments
            if stripped.startswith('#'):
                comment_chars += len(stripped)
            # Code
            elif stripped:
                code_chars += len(stripped)
        
        return {
            'code_chars': code_chars,
            'comment_chars': comment_chars,
            'prose_chars': prose_chars,
            'whitespace_chars': whitespace_chars,
            'total_chars': len(content)
        }
    
    def estimate_context_usage(self, tokens: int, context_limit: int = 32000) -> Dict[str, any]:
        """
        Estimate how much of the context window is used
        """
        usage_percent = (tokens / context_limit) * 100
        remaining = context_limit - tokens
        
        # Determine status
        if usage_percent <= 75:
            status = "optimal"
        elif usage_percent <= 90:
            status = "good"
        elif usage_percent <= 98:
            status = "tight"
        else:
            status = "overflow"
        
        return {
            'tokens_used': tokens,
            'context_limit': context_limit,
            'usage_percent': round(usage_percent, 1),
            'remaining_tokens': remaining,
            'status': status,
            'can_add_tokens': max(0, remaining - 100)  # Leave 100 token buffer
        }
    
    def optimize_for_context(self, content: str, target_tokens: int) -> Dict[str, any]:
        """
        Suggest compression strategies to fit within token budget
        """
        current_estimate = self.estimate_tokens(content)
        current_tokens = current_estimate['total_tokens']
        
        if current_tokens <= target_tokens:
            return {
                'needs_compression': False,
                'current_tokens': current_tokens,
                'target_tokens': target_tokens,
                'compression_ratio': 1.0
            }
        
        # Calculate required compression
        required_ratio = current_tokens / target_tokens
        
        strategies = []
        
        if required_ratio < 1.5:
            strategies.append("Remove comments and docstrings")
            strategies.append("Minimize whitespace")
        elif required_ratio < 2.0:
            strategies.append("Use heavy compression (structure only)")
            strategies.append("Remove non-critical functions")
        elif required_ratio < 5.0:
            strategies.append("Apply meta-sampling (20% preservation)")
            strategies.append("Use aggressive pattern extraction")
        else:
            strategies.append("Use extreme compression (signatures only)")
            strategies.append("Consider splitting into multiple contexts")
            strategies.append("Focus on most critical files only")
        
        return {
            'needs_compression': True,
            'current_tokens': current_tokens,
            'target_tokens': target_tokens,
            'compression_ratio': required_ratio,
            'strategies': strategies
        }
    
    def batch_estimate(self, files: Dict[str, str]) -> Dict[str, any]:
        """
        Estimate tokens for multiple files
        """
        total_tokens = 0
        file_estimates = {}
        
        for filepath, content in files.items():
            estimate = self.estimate_tokens(content)
            file_estimates[filepath] = estimate
            total_tokens += estimate['total_tokens']
        
        # Add overhead for file separators
        separator_tokens = len(files) * 5  # Approximately 5 tokens per separator
        total_tokens += separator_tokens
        
        return {
            'total_tokens': total_tokens,
            'file_count': len(files),
            'separator_overhead': separator_tokens,
            'file_estimates': file_estimates,
            'average_tokens_per_file': total_tokens // max(1, len(files))
        }


def test_token_estimator():
    """Test the token estimator"""
    
    estimator = TokenEstimator("gpt-4")
    
    # Test code content
    code_sample = """
import os
import sys
from typing import Dict, List

class DataProcessor:
    def __init__(self):
        self.data = []
        
    def process(self, items: List[str]) -> Dict[str, int]:
        '''Process items and return counts'''
        result = {}
        for item in items:
            result[item] = len(item)
        return result
"""
    
    print("🔍 TOKEN ESTIMATION TEST")
    print("=" * 60)
    
    # Test single file
    estimate = estimator.estimate_tokens(code_sample)
    print(f"\nCode sample ({len(code_sample)} chars):")
    print(f"  Total tokens: {estimate['total_tokens']}")
    print(f"  Breakdown: {estimate['breakdown']}")
    print(f"  Effective ratio: {estimate['effective_ratio']:.1f} chars/token")
    
    # Test context usage
    usage = estimator.estimate_context_usage(estimate['total_tokens'])
    print(f"\nContext usage:")
    print(f"  Status: {usage['status']}")
    print(f"  Usage: {usage['usage_percent']}%")
    print(f"  Remaining: {usage['remaining_tokens']} tokens")
    
    # Test compression suggestions
    large_content = code_sample * 500  # Simulate large file
    optimization = estimator.optimize_for_context(large_content, 10000)
    
    if optimization['needs_compression']:
        print(f"\nCompression needed:")
        print(f"  Current: {optimization['current_tokens']} tokens")
        print(f"  Target: {optimization['target_tokens']} tokens")
        print(f"  Required ratio: {optimization['compression_ratio']:.1f}x")
        print(f"  Strategies:")
        for strategy in optimization['strategies']:
            print(f"    - {strategy}")
    
    return True


if __name__ == "__main__":
    test_token_estimator()
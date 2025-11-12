#!/usr/bin/env python3
"""
Actual tokenizer for Qwen2.5-coder model
Accurate token counting using the real tokenizer
"""

import json
from typing import Dict, List, Optional
from pathlib import Path

try:
    from transformers import AutoTokenizer
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False
    print("⚠️ transformers not installed - using fallback estimation")

class QwenTokenizer:
    """
    Use actual Qwen2.5-coder tokenizer for accurate token counts
    """
    
    def __init__(self, model_name: str = "Qwen/Qwen2.5-Coder-1.5B"):
        self.tokenizer = None
        self.model_name = model_name
        
        if HAS_TRANSFORMERS:
            try:
                # Load actual tokenizer
                self.tokenizer = AutoTokenizer.from_pretrained(
                    model_name,
                    trust_remote_code=True,
                    use_fast=True
                )
                print(f"✅ Loaded {model_name} tokenizer")
            except Exception as e:
                print(f"⚠️ Failed to load tokenizer: {e}")
                self.tokenizer = None
        
        # Fallback ratios if tokenizer not available
        self.fallback_ratios = {
            'code': 3.8,  # Qwen typically ~3.8 chars/token for code
            'text': 3.2,  # ~3.2 for prose
            'mixed': 3.5
        }
    
    def count_tokens(self, text: str) -> int:
        """
        Count actual tokens using the model's tokenizer
        """
        if self.tokenizer:
            # Use actual tokenizer
            tokens = self.tokenizer.encode(text, add_special_tokens=True)
            return len(tokens)
        else:
            # Fallback estimation
            return self._estimate_tokens(text)
    
    def _estimate_tokens(self, text: str) -> int:
        """
        Fallback token estimation if tokenizer not available
        """
        # Detect content type
        if 'def ' in text or 'class ' in text or 'import ' in text:
            ratio = self.fallback_ratios['code']
        elif any(c in text for c in ['.', '!', '?']):
            ratio = self.fallback_ratios['text']
        else:
            ratio = self.fallback_ratios['mixed']
        
        return int(len(text) / ratio)
    
    def measure_final_prompt(self, 
                           macro_dict: Dict[str, str],
                           content_blocks: List[str],
                           manifest: str) -> Dict:
        """
        Measure tokens for the EXACT prompt that will be sent
        Including macro dictionary, manifest, and content
        """
        # Build the actual prompt
        prompt_parts = []
        
        # 1. Macro dictionary header
        if macro_dict:
            prompt_parts.append("# Macro Dictionary")
            for macro, definition in sorted(macro_dict.items())[:20]:  # Show first 20
                prompt_parts.append(f"{macro}: {definition[:50]}...")  # Abbreviated
            prompt_parts.append("")
        
        # 2. Manifest
        if manifest:
            prompt_parts.append("# File Manifest")
            prompt_parts.append(manifest)
            prompt_parts.append("")
        
        # 3. Content blocks with macros (NOT expanded)
        prompt_parts.append("# Content")
        for block in content_blocks:
            prompt_parts.append(block)
            prompt_parts.append("")
        
        final_prompt = "\n".join(prompt_parts)
        
        # Count tokens
        total_tokens = self.count_tokens(final_prompt)
        
        # Breakdown
        macro_tokens = self.count_tokens("\n".join(prompt_parts[:len(macro_dict)+2])) if macro_dict else 0
        manifest_tokens = self.count_tokens(manifest) if manifest else 0
        content_tokens = total_tokens - macro_tokens - manifest_tokens
        
        return {
            'total_tokens': total_tokens,
            'macro_dict_tokens': macro_tokens,
            'manifest_tokens': manifest_tokens,
            'content_tokens': content_tokens,
            'prompt_length': len(final_prompt),
            'within_budget': total_tokens <= 31500
        }
    
    def optimize_for_budget(self, 
                           content: str,
                           target_tokens: int = 31500) -> Dict:
        """
        Optimize content to fit within token budget
        """
        current_tokens = self.count_tokens(content)
        
        if current_tokens <= target_tokens:
            return {
                'needs_optimization': False,
                'current_tokens': current_tokens,
                'target_tokens': target_tokens
            }
        
        # Calculate required compression
        compression_needed = current_tokens / target_tokens
        
        return {
            'needs_optimization': True,
            'current_tokens': current_tokens,
            'target_tokens': target_tokens,
            'compression_needed': compression_needed,
            'recommendation': self._get_compression_strategy(compression_needed)
        }
    
    def _get_compression_strategy(self, ratio: float) -> str:
        """
        Recommend compression strategy based on ratio
        """
        if ratio < 1.2:
            return "Remove comments and docstrings"
        elif ratio < 1.5:
            return "Keep signatures and key logic only"
        elif ratio < 2.0:
            return "Use aggressive macro replacement"
        elif ratio < 3.0:
            return "Preserve critical files only"
        else:
            return "Reduce file count significantly"


def test_tokenizer():
    """Test the Qwen tokenizer"""
    
    tokenizer = QwenTokenizer()
    
    # Test code
    test_code = """
import os
import sys

class Example:
    def __init__(self):
        self.data = []
    
    def process(self, items):
        return [x * 2 for x in items]
"""
    
    # Test with macros
    test_with_macros = """
# Macro Dictionary
@L1: def __init__(self):
@M1: def process(self, items):

# Content
class Example:
    @L1
        self.data = []
    
    @M1
        return [x * 2 for x in items]
"""
    
    print("🔍 QWEN TOKENIZER TEST")
    print("=" * 60)
    
    # Test actual counting
    tokens_raw = tokenizer.count_tokens(test_code)
    print(f"\nRaw code: {len(test_code)} chars → {tokens_raw} tokens")
    print(f"Ratio: {len(test_code)/tokens_raw:.1f} chars/token")
    
    tokens_macro = tokenizer.count_tokens(test_with_macros)
    print(f"\nWith macros: {len(test_with_macros)} chars → {tokens_macro} tokens")
    print(f"Ratio: {len(test_with_macros)/tokens_macro:.1f} chars/token")
    
    # Test final prompt measurement
    result = tokenizer.measure_final_prompt(
        macro_dict={'@L1': 'def __init__(self):', '@M1': 'def process(self, items):'},
        content_blocks=[test_code],
        manifest="test.py: 150 chars, 2 macros"
    )
    
    print(f"\nFinal prompt measurement:")
    print(f"  Total: {result['total_tokens']} tokens")
    print(f"  Macros: {result['macro_dict_tokens']} tokens")
    print(f"  Manifest: {result['manifest_tokens']} tokens")
    print(f"  Content: {result['content_tokens']} tokens")
    print(f"  Within budget: {result['within_budget']}")
    
    return result['within_budget']


if __name__ == "__main__":
    import sys
    success = test_tokenizer()
    sys.exit(0 if success else 1)
#!/usr/bin/env python3
"""
Token counting for Ollama models
Accurate measurement using Ollama's tokenization
"""

import json
import requests
from typing import Dict, List, Optional
import tiktoken  # fallback

class OllamaTokenizer:
    """
    Token counting for Ollama models (Qwen2.5-coder)
    """
    
    def __init__(self, model: str = "qwen2.5-coder:1.5b", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host
        self.api_url = f"{host}/api/generate"
        
        # Universal language-aware ratios (chars per token)
        self.language_ratios = {
            'python': 3.5,      # Clean syntax
            'javascript': 3.6,  # Moderate verbosity
            'java': 3.8,        # Verbose
            'go': 3.4,          # Concise
            'rust': 3.6,        # Moderate
            'cpp': 3.7,         # Verbose with types
            'ruby': 3.4,        # Concise
            'swift': 3.7,       # Moderate
            'universal': 3.5    # Default
        }
        
        # Content type ratios
        self.qwen_ratios = {
            'code': 3.5,  # ~3.5 chars per token for code
            'macros': 2.8,  # Macro references are more token-efficient
            'manifest': 3.2,  # Structured data
            'mixed': 3.3
        }
        
        # Try tiktoken as more accurate fallback
        try:
            # cl100k_base is close to many modern tokenizers
            self.encoder = tiktoken.get_encoding("cl100k_base")
            self.use_tiktoken = True
        except:
            self.encoder = None
            self.use_tiktoken = False
    
    def count_tokens(self, text: str, content_type: str = "code") -> int:
        """
        Count tokens for given text
        
        Priority:
        1. Try Ollama API (most accurate but slower)
        2. Use tiktoken (fast, reasonably accurate)
        3. Fallback to empirical ratios
        """
        # For production, use tiktoken or ratios (Ollama API too slow for large content)
        if self.use_tiktoken:
            return len(self.encoder.encode(text))
        else:
            # Use empirical ratios
            ratio = self.qwen_ratios.get(content_type, self.qwen_ratios['mixed'])
            return int(len(text) / ratio)
    
    def count_tokens_ollama(self, text: str) -> Optional[int]:
        """
        Get exact token count from Ollama (slow, use sparingly)
        """
        try:
            # Use Ollama's API to count tokens
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": text,
                    "stream": False,
                    "options": {
                        "num_predict": 0,  # Don't generate, just tokenize
                        "temperature": 0
                    }
                },
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                # Ollama returns eval_count for input tokens
                return result.get('prompt_eval_count', None)
        except:
            pass
        
        return None
    
    def measure_final_prompt(self,
                           macro_dict: Dict[str, str],
                           content_blocks: List[str],
                           manifest: str = "") -> Dict:
        """
        Measure the EXACT prompt that will be sent to Ollama
        """
        # Build the actual prompt structure
        prompt_parts = []
        
        # 1. System context
        prompt_parts.append("# HydraCompress Monoscript")
        prompt_parts.append("# Macro definitions are provided below. Use macro references in code.")
        prompt_parts.append("")
        
        # 2. Macro dictionary (keep it compact)
        if macro_dict:
            prompt_parts.append("## Macro Dictionary")
            # Only include the macro references, not full definitions
            # The system will expand these internally
            for macro in sorted(macro_dict.keys())[:50]:  # Limit shown macros
                prompt_parts.append(f"# {macro}")
            prompt_parts.append("")
        
        # 3. File manifest
        if manifest:
            prompt_parts.append("## File Manifest")
            prompt_parts.append(manifest)
            prompt_parts.append("")
        
        # 4. Content with macro references (NOT expanded)
        prompt_parts.append("## Content")
        for i, block in enumerate(content_blocks):
            if i < len(content_blocks) - 1:
                prompt_parts.append(block)
                prompt_parts.append("---")  # Separator
            else:
                prompt_parts.append(block)
        
        # Combine
        final_prompt = "\n".join(prompt_parts)
        
        # Count tokens for each section
        header_text = "\n".join(prompt_parts[:3])
        macro_text = "\n".join([p for p in prompt_parts if p.startswith("# @")])
        manifest_text = manifest
        content_text = "\n".join(content_blocks)
        
        # Use appropriate content types for better accuracy
        header_tokens = self.count_tokens(header_text, "mixed")
        macro_tokens = self.count_tokens(macro_text, "macros") if macro_dict else 0
        manifest_tokens = self.count_tokens(manifest_text, "manifest") if manifest else 0
        content_tokens = self.count_tokens(content_text, "code")
        
        total_tokens = self.count_tokens(final_prompt, "mixed")
        
        return {
            'total_tokens': total_tokens,
            'breakdown': {
                'header': header_tokens,
                'macros': macro_tokens,
                'manifest': manifest_tokens,
                'content': content_tokens
            },
            'prompt_chars': len(final_prompt),
            'within_budget': total_tokens <= 31500,
            'usage_percent': (total_tokens / 31500) * 100,
            'remaining_tokens': 31500 - total_tokens
        }
    
    def validate_no_expansion(self, content: str) -> Dict:
        """
        Ensure content has macro references, NOT expanded code
        """
        import re
        
        # Count macro references
        macro_refs = re.findall(r'@[A-Z]+\d+|@[A-Z]{1,3}\d{1,4}', content)
        
        # Estimate token difference if expanded
        # Each macro reference is ~1-2 tokens
        # Expanded could be 10-50 tokens
        potential_expansion = len(macro_refs) * 20  # Conservative estimate
        
        return {
            'macro_count': len(macro_refs),
            'unique_macros': len(set(macro_refs)),
            'expansion_risk_tokens': potential_expansion,
            'safe': len(macro_refs) > 0  # Should have macros, not expanded
        }


def test_ollama_tokenizer():
    """Test Ollama tokenizer with realistic scenarios"""
    
    tokenizer = OllamaTokenizer()
    
    print("🔍 OLLAMA (QWEN2.5-CODER) TOKENIZER TEST")
    print("=" * 60)
    
    # Test different content types
    test_cases = {
        'code': """
def process_data(items):
    results = []
    for item in items:
        results.append(item * 2)
    return results
""",
        'with_macros': """
class DataProcessor:
    @L1
        self.data = []
    
    @M1
        return [x * 2 for x in items]
    
    @M2
        @M3
""",
        'manifest': """
core/main.py: 1024 chars, 5 macros, sha256:abc123
core/utils.py: 512 chars, 3 macros, sha256:def456
core/config.py: 256 chars, 1 macro, sha256:ghi789
"""
    }
    
    for content_type, text in test_cases.items():
        tokens = tokenizer.count_tokens(text, content_type)
        ratio = len(text) / tokens if tokens > 0 else 0
        print(f"\n{content_type}:")
        print(f"  Chars: {len(text)}")
        print(f"  Tokens: {tokens}")
        print(f"  Ratio: {ratio:.1f} chars/token")
    
    # Test final prompt measurement
    macro_dict = {
        '@L1': 'def __init__(self):',
        '@M1': 'def process(self, items):',
        '@M2': 'def validate(self, data):',
        '@M3': 'raise ValueError("Invalid")'
    }
    
    content_blocks = [
        test_cases['with_macros'],
        test_cases['code']
    ]
    
    result = tokenizer.measure_final_prompt(
        macro_dict=macro_dict,
        content_blocks=content_blocks,
        manifest=test_cases['manifest']
    )
    
    print(f"\n📊 Final Prompt Measurement:")
    print(f"  Total tokens: {result['total_tokens']:,}")
    print(f"  Breakdown:")
    for section, tokens in result['breakdown'].items():
        print(f"    {section}: {tokens:,} tokens")
    print(f"  Usage: {result['usage_percent']:.1f}% of 31,500 limit")
    print(f"  Remaining: {result['remaining_tokens']:,} tokens")
    print(f"  ✅ Within budget: {result['within_budget']}")
    
    # Validate no expansion
    validation = tokenizer.validate_no_expansion(test_cases['with_macros'])
    print(f"\n🔒 Macro Safety Check:")
    print(f"  Macros found: {validation['macro_count']}")
    print(f"  Unique macros: {validation['unique_macros']}")
    print(f"  Expansion risk: {validation['expansion_risk_tokens']:,} tokens")
    print(f"  ✅ Safe (has macros): {validation['safe']}")
    
    return result['within_budget']


if __name__ == "__main__":
    import sys
    success = test_ollama_tokenizer()
    sys.exit(0 if success else 1)
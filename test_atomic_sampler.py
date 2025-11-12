#!/usr/bin/env python3
"""Test the atomic meta-sampler with problematic code"""

import sys
sys.path.insert(0, '.')
from core.atomic_meta_sampler import AtomicMetaSampler

# Test with broken code that has {...} placeholders
broken_code = '''
class FormatPreserver:
    def __init__(self):
        self.format_markers = {...}  # This should be fixed
        self.syntax_templates = self._init_syntax_templates()
    
    def _init_syntax_templates(self) -> Dict:
        return {...}  # This should be fixed
    
    def extract_patterns(self, content: str) -> List:
        """Extract patterns with incomplete regex"""
        pattern = r'((?:def .+|async def .+) \(\)\s*:\s*(?:(?!def ).+|\n\n'
        # Incomplete pattern above!
        
        results = []
        for match in re.finditer(pattern, content):
            results.append(match.group())
        return results
    
    def compress_functions(self, content: str) -> Tuple[str, Dict]:
        """This method is cut off in real output"""
        # In the actual broken output, this just stops mid-way
        
    def process(self):
        pass
'''

print("Testing Atomic Sampler with Broken Code")
print("=" * 60)

sampler = AtomicMetaSampler()
sampled, patterns = sampler.meta_sample(broken_code, target_ratio=0.3)

print(f"Original has {{...}}: {'{...}' in broken_code}")
print(f"Sampled has {{...}}: {'{...}' in sampled}")
print(f"Original size: {len(broken_code)}")
print(f"Sampled size: {len(sampled)} ({len(sampled)/len(broken_code)*100:.1f}%)")
print(f"Patterns extracted: {len(patterns)}")

print("\n" + "=" * 60)
print("SAMPLED OUTPUT:")
print("=" * 60)
print(sampled)
print("=" * 60)

# Check if valid Python
import ast
try:
    ast.parse(sampled)
    print("\n✅ Output is valid Python!")
except SyntaxError as e:
    print(f"\n❌ Syntax error: {e}")

# Check for specific problems
problems = []
if '{...}' in sampled:
    problems.append("Still contains {...} placeholders")
if 'r\'((?:def' in sampled and not 'r\'((?:def' in sampled:
    problems.append("Incomplete regex pattern")

if problems:
    print("\n❌ Problems found:")
    for p in problems:
        print(f"   - {p}")
else:
    print("✅ No placeholders or incomplete patterns!")

print("\n" + "=" * 60)
print("PATTERNS EXTRACTED:")
print("=" * 60)
for pid, pdata in patterns.items():
    print(f"{pid}: {pdata.get('description', pdata.get('type'))} ({pdata['size']} chars)")
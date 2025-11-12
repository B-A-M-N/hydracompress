#!/usr/bin/env python3
"""
Simple test for improved code preservation
"""

import asyncio
import sys
import os
import re

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

async def test_code_preservation():
    """Test that the improved system preserves actual code implementations"""
    
    # Create test files that should result in combinable code
    test_files = {
        'core_engine.py': '''
import asyncio
from typing import Dict, List

class CompressionEngine:
    """Main compression engine"""
    
    def __init__(self, ratio: float = 10.0):
        self.target_ratio = ratio
        self.stats = {'processed': 0, 'errors': 0}
    
    async def compress_files(self, files: Dict[str, str]) -> Dict:
        """Compress multiple files"""
        results = {}
        for filename, content in files.items():
            try:
                compressed = await self.compress_single(filename, content)
                results[filename] = compressed
                self.stats['processed'] += 1
            except Exception as e:
                results[filename] = f"Error: {str(e)}"
                self.stats['errors'] += 1
        return results
    
    async def compress_single(self, filename: str, content: str) -> str:
        """Compress a single file"""
        if len(content) > 1000:
            return self.heavy_compression(content)
        else:
            return self.light_compression(content)
    
    def heavy_compression(self, content: str) -> str:
        """Heavy compression method"""
        lines = content.split('\n')
        important_lines = []
        for line in lines:
            if any(kw in line for kw in ['class ', 'def ', 'import ', 'return ']):
                important_lines.append(line)
        return '\n'.join(important_lines)
    
    def light_compression(self, content: str) -> str:
        """Light compression method"""
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        return '\n'.join(lines)
    
    def get_stats(self) -> Dict:
        """Get processing statistics"""
        return self.stats.copy()

def create_engine():
    return CompressionEngine()
''',
        
        'utility_helper.py': '''
import os
from pathlib import Path
from typing import Optional, List

class FileHelper:
    """Helper for file operations"""
    
    def __init__(self, base_path: str = "."):
        self.base_path = Path(base_path)
    
    def process_files(self, patterns: List[str]) -> List[Path]:
        """Find files matching patterns"""
        found_files = []
        for pattern in patterns:
            matches = list(self.base_path.glob(pattern))
            found_files.extend(matches)
        return found_files
    
    def read_file_content(self, file_path: Path) -> Optional[str]:
        """Read file content safely"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return None
    
    def write_compressed(self, content: str, output_path: Path) -> bool:
        """Write compressed content to file"""
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except Exception as e:
            print(f"Error writing to {output_path}: {e}")
            return False

def create_helper():
    return FileHelper()
''',
        
        'test_basic.py': '''
import unittest

class TestBasic(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(1 + 1, 2)
    
    def test_string(self):
        self.assertEqual("hello".upper(), "HELLO")

if __name__ == '__main__':
    unittest.main()
''',
        
        '__init__.py': '''"""Package init"""
from .core_engine import CompressionEngine
from .utility_helper import FileHelper
'''
    }
    
    print(f"🧪 Testing code preservation with {len(test_files)} files")
    total_size = sum(len(content) for content in test_files.values())
    print(f"Total original size: {total_size:,} characters")
    
    # Test with the improved framework
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    query = "combine the compression engine with file utilities to create a batch processor"
    amplified = await framework.amplify_context(query, test_files)
    
    print(f"\n📊 RESULTS:")
    print(f"Files included: {len(amplified.content_blocks)}")
    print(f"Original: {amplified.original_size:,} chars")
    print(f"Compressed: {amplified.amplified_size:,} chars") 
    print(f"Ratio: {amplified.amplification_factor:.1f}x")
    print(f"Tokens: ~{amplified.amplified_size // 4:,}")
    
    # Analyze quality of preserved code
    all_content = "\n".join(block['compressed'] for block in amplified.content_blocks)
    
    functions = len(re.findall(r'def\s+\w+', all_content))
    classes = len(re.findall(r'class\s+\w+', all_content))
    imports = len(re.findall(r'(?:import|from)\s+', all_content))
    returns = len(re.findall(r'return\s+', all_content))
    assignments = len(re.findall(r'\w+\\s*=', all_content))
    
    print(f"\n🔍 CODE ANALYSIS:")
    print(f"Functions: {functions}")
    print(f"Classes: {classes}")
    print(f"Imports: {imports}")
    print(f"Return statements: {returns}")
    print(f"Assignments: {assignments}")
    
    # Check if we have actual implementations vs just patterns
    total_lines = len([line for line in all_content.split('\n') if line.strip()])
    implementation_lines = returns + assignments
    impl_ratio = implementation_lines / total_lines if total_lines > 0 else 0
    
    print(f"Implementation ratio: {impl_ratio:.1%} ({implementation_lines}/{total_lines})")
    
    # Success criteria
    has_code = functions >= 3 and classes >= 2
    has_implementations = impl_ratio >= 0.1  # At least 10% actual code
    within_budget = amplified.amplified_size // 4 <= 7500
    all_files = len(amplified.content_blocks) == len(test_files)
    
    print(f"\n✅ SUCCESS CHECK:")
    print(f"Has functions/classes: {'✅' if has_code else '❌'}")
    print(f"Has implementations: {'✅' if has_implementations else '❌'} ({impl_ratio:.1%})")
    print(f"Within 7.5K tokens: {'✅' if within_budget else '❌'}")
    print(f"All files included: {'✅' if all_files else '❌'}")
    
    success = has_code and has_implementations and within_budget and all_files
    
    if success:
        print(f"\n🎉 SUCCESS! LLM will receive combinable code with real implementations!")
    else:
        print(f"\n💔 Still needs work - showing sample of what LLM sees:")
        print("-" * 50)
        print(all_content[:800])
    
    return success

def main():
    print("🔧 TESTING IMPROVED CODE PRESERVATION")
    print("=" * 50)
    
    success = asyncio.run(test_code_preservation())
    
    print(f"\n{'='*50}")
    if success:
        print("🎉 THE PATTERN PROBLEM IS SOLVED!")
        print("✅ LLM gets actual implementations, not skeletons")
    else:
        print("💡 Still generating skeleton code")
    
    return success

if __name__ == "__main__":
    main()
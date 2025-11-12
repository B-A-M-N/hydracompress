#!/usr/bin/env python3
"""
Debug what compressed content actually looks like
"""

import asyncio
import sys
import os
import re

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

from core.context_amplification_framework import ContextAmplificationFramework

async def debug_compression_content():
    """Debug the actual compressed content being sent to LLM"""
    
    # Create realistic test files that represent the actual codebase
    test_files = {
        'syntax_preserving_compressor.py': '''#!/usr/bin/env python3
"""
Syntax Preserving Compressor - Maintains code structure during compression
"""

import re
import ast
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class CompressionResult:
    compressed_code: str
    compression_ratio: float
    syntax_preserved: bool

class SyntaxPreservingCompressor:
    """
    Compresses code while preserving syntactic structure
    """
    
    def __init__(self):
        self.patterns = {}
        self.keywords = ['def', 'class', 'import', 'from', 'if', 'for', 'while']
        
    def compress(self, code: str) -> CompressionResult:
        """
        Compress code while maintaining syntax
        """
        # Parse AST to understand structure
        try:
            tree = ast.parse(code)
            preserved_elements = self.extract_syntax_elements(tree)
        except SyntaxError:
            preserved_elements = self.fallback_parsing(code)
        
        # Apply compression
        compressed = self.apply_syntax_aware_compression(code, preserved_elements)
        ratio = len(code) / len(compressed) if compressed else 1.0
        
        return CompressionResult(
            compressed_code=compressed,
            compression_ratio=ratio,
            syntax_preserved=self.validate_syntax(compressed)
        )
    
    def extract_syntax_elements(self, tree) -> Dict:
        """Extract key syntax elements from AST"""
        elements = {
            'functions': [],
            'classes': [],
            'imports': [],
            'variables': []
        }
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                elements['functions'].append(node.name)
            elif isinstance(node, ast.ClassDef):
                elements['classes'].append(node.name)
            elif isinstance(node, ast.Import):
                elements['imports'].extend(alias.name for alias in node.names)
        
        return elements
    
    def apply_syntax_aware_compression(self, code: str, elements: Dict) -> str:
        """Apply compression while preserving syntax"""
        lines = code.split('\\n')
        compressed_lines = []
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
                
            # Preserve function/class definitions
            if any(keyword in line for keyword in ['def ', 'class ']):
                compressed_lines.append(line)
            # Preserve imports
            elif line.startswith(('import ', 'from ')):
                compressed_lines.append(line)
            # Preserve control structures
            elif any(keyword in line for keyword in ['if ', 'for ', 'while ', 'return ']):
                compressed_lines.append(line[:80])  # Truncate long lines
        
        return '\\n'.join(compressed_lines)
    
    def validate_syntax(self, code: str) -> bool:
        """Validate that compressed code maintains syntax"""
        try:
            ast.parse(code)
            return True
        except SyntaxError:
            return False

def main():
    compressor = SyntaxPreservingCompressor()
    return compressor
''',
        
        'pattern_extractor.py': '''#!/usr/bin/env python3
"""
Pattern Extractor - Identifies and extracts recurring patterns
"""

import re
from collections import Counter, defaultdict
from typing import Dict, List, Set, Pattern

class PatternExtractor:
    """
    Extracts recurring patterns from code for compression
    """
    
    def __init__(self, min_pattern_length: int = 20, min_occurrences: int = 3):
        self.min_pattern_length = min_pattern_length
        self.min_occurrences = min_occurrences
        self.patterns = {}
        self.pattern_cache = {}
    
    def extract_patterns(self, code: str) -> Dict[str, str]:
        """
        Extract all recurring patterns from code
        """
        patterns = {}
        
        # Extract line patterns
        line_patterns = self.extract_line_patterns(code)
        patterns.update(line_patterns)
        
        # Extract block patterns
        block_patterns = self.extract_block_patterns(code)
        patterns.update(block_patterns)
        
        # Extract expression patterns
        expr_patterns = self.extract_expression_patterns(code)
        patterns.update(expr_patterns)
        
        return patterns
    
    def extract_line_patterns(self, code: str) -> Dict[str, str]:
        """Extract recurring line patterns"""
        lines = [line.strip() for line in code.split('\\n') if line.strip()]
        line_counts = Counter(lines)
        
        patterns = {}
        pattern_id = 1
        
        for line, count in line_counts.items():
            if count >= self.min_occurrences and len(line) >= self.min_pattern_length:
                patterns[f"LINE_{pattern_id:03d}"] = line
                pattern_id += 1
        
        return patterns
    
    def extract_block_patterns(self, code: str) -> Dict[str, str]:
        """Extract recurring code block patterns"""
        # Find function/class blocks
        function_blocks = re.findall(
            r'def\\s+\\w+\\s*\\([^)]*\\):[^\\n]*(?:\\n(?:    |\\t)[^\\n]*)*',
            code
        )
        
        class_blocks = re.findall(
            r'class\\s+\\w+[^:]*:[^\\n]*(?:\\n(?:    |\\t)[^\\n]*)*',
            code
        )
        
        all_blocks = function_blocks + class_blocks
        block_counts = Counter(all_blocks)
        
        patterns = {}
        pattern_id = 1
        
        for block, count in block_counts.items():
            if count >= 2:  # Lower threshold for blocks
                patterns[f"BLOCK_{pattern_id:03d}"] = block
                pattern_id += 1
        
        return patterns
    
    def extract_expression_patterns(self, code: str) -> Dict[str, str]:
        """Extract recurring expression patterns"""
        # Find common expressions
        expressions = re.findall(r'\\w+\\s*=\\s*[^\\n]+', code)
        expr_counts = Counter(expressions)
        
        patterns = {}
        pattern_id = 1
        
        for expr, count in expr_counts.items():
            if count >= self.min_occurrences:
                patterns[f"EXPR_{pattern_id:03d}"] = expr
                pattern_id += 1
        
        return patterns
    
    def apply_patterns(self, code: str, patterns: Dict[str, str]) -> str:
        """Apply extracted patterns to compress code"""
        compressed = code
        
        # Sort patterns by length (longest first for better compression)
        sorted_patterns = sorted(patterns.items(), key=lambda x: len(x[1]), reverse=True)
        
        for pattern_id, pattern_text in sorted_patterns:
            if pattern_text in compressed:
                compressed = compressed.replace(pattern_text, f"@{pattern_id}")
        
        return compressed

def create_pattern_extractor():
    return PatternExtractor()
''',
        
        'compression_engine.py': '''#!/usr/bin/env python3
"""
Main Compression Engine - Orchestrates the compression process
"""

from typing import Dict, List, Optional, Any
import asyncio
from dataclasses import dataclass

@dataclass
class CompressionConfig:
    target_ratio: float = 10.0
    preserve_syntax: bool = True
    min_file_size: int = 100
    max_compression: float = 50.0

class CompressionEngine:
    """
    Main engine that orchestrates the compression process
    """
    
    def __init__(self, config: CompressionConfig = None):
        self.config = config or CompressionConfig()
        self.compressors = {}
        self.stats = {'files_processed': 0, 'total_compression': 0}
    
    async def compress_files(self, files: Dict[str, str]) -> Dict[str, Any]:
        """
        Compress multiple files with adaptive strategies
        """
        results = {}
        
        for filename, content in files.items():
            compression_result = await self.compress_single_file(filename, content)
            results[filename] = compression_result
            self.stats['files_processed'] += 1
        
        return results
    
    async def compress_single_file(self, filename: str, content: str) -> Dict[str, Any]:
        """
        Compress a single file based on its characteristics
        """
        # Determine file type and appropriate compression strategy
        file_type = self.detect_file_type(filename, content)
        compression_strategy = self.select_compression_strategy(file_type, len(content))
        
        # Apply compression
        compressed_content = await self.apply_compression(content, compression_strategy)
        
        return {
            'original_size': len(content),
            'compressed_size': len(compressed_content),
            'compression_ratio': len(content) / len(compressed_content),
            'strategy': compression_strategy,
            'content': compressed_content
        }
    
    def detect_file_type(self, filename: str, content: str) -> str:
        """Detect the type of file for appropriate compression"""
        if filename.endswith('.py'):
            if 'class ' in content and 'def ' in content:
                return 'python_class'
            elif 'def ' in content:
                return 'python_function'
            else:
                return 'python_script'
        elif filename.endswith('.js'):
            return 'javascript'
        elif filename.endswith('.md'):
            return 'markdown'
        else:
            return 'text'
    
    def select_compression_strategy(self, file_type: str, size: int) -> str:
        """Select appropriate compression strategy"""
        if size < 500:
            return 'minimal'
        elif size < 2000:
            return 'moderate'
        elif file_type == 'python_class':
            return 'structure_preserving'
        else:
            return 'aggressive'
    
    async def apply_compression(self, content: str, strategy: str) -> str:
        """Apply the selected compression strategy"""
        if strategy == 'minimal':
            return self.minimal_compression(content)
        elif strategy == 'moderate':
            return self.moderate_compression(content)
        elif strategy == 'structure_preserving':
            return self.structure_preserving_compression(content)
        else:
            return self.aggressive_compression(content)
    
    def minimal_compression(self, content: str) -> str:
        """Minimal compression - just remove extra whitespace"""
        return re.sub(r'\\s+', ' ', content).strip()
    
    def moderate_compression(self, content: str) -> str:
        """Moderate compression - remove comments and extra whitespace"""
        # Remove comments
        content = re.sub(r'#.*$', '', content, flags=re.MULTILINE)
        # Remove extra whitespace
        content = re.sub(r'\\s+', ' ', content)
        return content.strip()
    
    def structure_preserving_compression(self, content: str) -> str:
        """Preserve code structure while compressing"""
        lines = content.split('\\n')
        preserved_lines = []
        
        for line in lines:
            line = line.strip()
            if any(keyword in line for keyword in ['class ', 'def ', 'import ', 'from ']):
                preserved_lines.append(line)
            elif line and not line.startswith('#'):
                # Keep non-comment lines but summarize long ones
                if len(line) > 80:
                    preserved_lines.append(line[:77] + '...')
                else:
                    preserved_lines.append(line)
        
        return '\\n'.join(preserved_lines)
    
    def aggressive_compression(self, content: str) -> str:
        """Aggressive compression - extract only essential elements"""
        essential_lines = []
        for line in content.split('\\n'):
            line = line.strip()
            if any(keyword in line for keyword in ['class ', 'def ', 'import ']):
                essential_lines.append(line.split(':')[0] + ':')
        
        return '\\n'.join(essential_lines) if essential_lines else content[:100]

def create_compression_engine():
    return CompressionEngine()
'''
    }
    
    print(f"🔍 DEBUGGING COMPRESSION CONTENT")
    print("=" * 60)
    print(f"Input: {len(test_files)} files")
    total_original = sum(len(content) for content in test_files.values())
    print(f"Original size: {total_original:,} chars")
    
    # Test compression
    framework = ContextAmplificationFramework()
    query = "combine these files into a single script"
    
    amplified = await framework.amplify_context(query, test_files)
    
    print(f"\n📊 COMPRESSION RESULTS:")
    print(f"Files in output: {len(amplified.content_blocks)}")
    print(f"Compressed size: {amplified.amplified_size:,} chars")
    print(f"Estimated tokens: {amplified.amplified_size // 4:,}")
    print(f"Compression factor: {amplified.amplification_factor:.1f}x")
    
    print(f"\n🔍 CONTENT ANALYSIS:")
    print("=" * 60)
    
    # Analyze each compressed file
    for i, block in enumerate(amplified.content_blocks):
        content = block['compressed']
        
        # Count patterns vs actual code
        pattern_refs = len(re.findall(r'@[A-Z0-9_]+', content))
        actual_lines = len([line for line in content.split('\\n') 
                           if line.strip() and not line.strip().startswith('@')])
        
        print(f"\n📄 {block['id']} ({block['compression_level']}):")
        print(f"   Size: {len(content)} chars")
        print(f"   Pattern refs: {pattern_refs}")
        print(f"   Actual lines: {actual_lines}")
        print(f"   Pattern ratio: {pattern_refs/(pattern_refs+actual_lines)*100:.1f}%" if pattern_refs + actual_lines > 0 else "   Pattern ratio: 0%")
        
        # Show first 200 chars
        preview = content[:200].replace('\\n', '\\\\n')
        print(f"   Preview: {preview}...")
        
        if i >= 2:  # Show only first 3 for brevity
            print(f"   ... and {len(amplified.content_blocks) - 3} more files")
            break
    
    # Overall pattern analysis
    all_content = ' '.join(block['compressed'] for block in amplified.content_blocks)
    total_pattern_refs = len(re.findall(r'@[A-Z0-9_]+', all_content))
    total_actual_lines = len([line for line in all_content.split('\\n') 
                             if line.strip() and not line.strip().startswith('@')])
    
    print(f"\n📈 OVERALL ANALYSIS:")
    print(f"Total pattern references: {total_pattern_refs}")
    print(f"Total actual code lines: {total_actual_lines}")
    overall_pattern_ratio = total_pattern_refs/(total_pattern_refs+total_actual_lines)*100 if total_pattern_refs + total_actual_lines > 0 else 0
    print(f"Overall pattern ratio: {overall_pattern_ratio:.1f}%")
    
    if overall_pattern_ratio > 50:
        print(f"🚨 TOO MANY PATTERNS! LLM will see mostly @REFS instead of actual code")
    elif overall_pattern_ratio > 30:
        print(f"⚠️ HIGH PATTERN USAGE - May reduce code comprehension")
    else:
        print(f"✅ GOOD BALANCE - LLM will see mostly actual code")
    
    return amplified, overall_pattern_ratio > 50

def main():
    print("Debugging compression content quality...")
    amplified, too_many_patterns = asyncio.run(debug_compression_content())
    
    print(f"\n{'='*60}")
    print(f"CONTENT QUALITY: {'❌ NEEDS IMPROVEMENT' if too_many_patterns else '✅ ACCEPTABLE'}")
    print(f"{'='*60}")
    
    if too_many_patterns:
        print("\n💡 RECOMMENDATIONS:")
        print("   1. Reduce pattern extraction threshold")
        print("   2. Increase actual code preservation in compression")
        print("   3. Use patterns only for truly repetitive boilerplate")
        print("   4. Preserve more function/class implementations")
    
    return not too_many_patterns

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Test the improved compression system
"""

import asyncio
import sys
import os
import re

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

from core.context_amplification_framework import ContextAmplificationFramework

async def test_improved_compression():
    """Test the improved compression system for code quality"""
    
    # Create realistic test files that represent actual codebase
    test_files = {
        'compression_engine.py': '''#!/usr/bin/env python3
"""
Main Compression Engine - Core system for compressing files
"""

import asyncio
import hashlib
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass

@dataclass
class CompressionResult:
    compressed_files: Dict[str, str]
    compression_ratio: float
    total_original_size: int
    total_compressed_size: int

class CompressionEngine:
    """
    Main engine that orchestrates file compression
    """
    
    def __init__(self, target_ratio: float = 10.0):
        self.target_ratio = target_ratio
        self.compressors = {}
        self.stats = {'files_processed': 0, 'bytes_saved': 0}
    
    async def compress_files(self, files: Dict[str, str]) -> CompressionResult:
        """
        Compress multiple files with intelligent strategies
        """
        compressed_files = {}
        total_original = 0
        total_compressed = 0
        
        for filename, content in files.items():
            original_size = len(content)
            compressed_content = await self.compress_single_file(filename, content)
            compressed_size = len(compressed_content)
            
            compressed_files[filename] = compressed_content
            total_original += original_size
            total_compressed += compressed_size
            
            self.stats['files_processed'] += 1
            self.stats['bytes_saved'] += (original_size - compressed_size)
        
        compression_ratio = total_original / total_compressed if total_compressed > 0 else 1.0
        
        return CompressionResult(
            compressed_files=compressed_files,
            compression_ratio=compression_ratio,
            total_original_size=total_original,
            total_compressed_size=total_compressed
        )
    
    async def compress_single_file(self, filename: str, content: str) -> str:
        """
        Compress a single file based on its characteristics
        """
        # Determine compression strategy based on file type and size
        if self.is_critical_file(filename):
            return self.light_compression(content)
        elif len(content) > 5000:
            return self.moderate_compression(content)
        else:
            return self.heavy_compression(content)
    
    def is_critical_file(self, filename: str) -> bool:
        """Check if file is critical and needs light compression"""
        critical_keywords = ['engine', 'core', 'main', 'compress', 'framework']
        return any(keyword in filename.lower() for keyword in critical_keywords)
    
    def light_compression(self, content: str) -> str:
        """Light compression - preserve most structure"""
        # Remove comments but keep code structure
        lines = []
        for line in content.split('\\n'):
            line = line.rstrip()
            if line and not line.strip().startswith('#'):
                lines.append(line)
        return '\\n'.join(lines)
    
    def moderate_compression(self, content: str) -> str:
        """Moderate compression - keep signatures and key logic"""
        preserved_lines = []
        for line in content.split('\\n'):
            line = line.strip()
            if any(kw in line for kw in ['class ', 'def ', 'import ', 'from ', 'return ']):
                preserved_lines.append(line)
            elif line and len(preserved_lines) > 0 and not line.startswith('#'):
                # Keep some implementation details
                if len(line) < 100:
                    preserved_lines.append(line)
        
        return '\\n'.join(preserved_lines)
    
    def heavy_compression(self, content: str) -> str:
        """Heavy compression - signatures only"""
        signatures = []
        signatures.extend(re.findall(r'^import.*$', content, re.MULTILINE))
        signatures.extend(re.findall(r'^from.*import.*$', content, re.MULTILINE))
        signatures.extend(re.findall(r'^(?:class|def)\\s+\\w+[^\\n]*', content, re.MULTILINE))
        
        return '\\n'.join(signatures[:20])

def create_compression_engine():
    return CompressionEngine()
''',
        
        'pattern_extractor.py': '''#!/usr/bin/env python3
"""
Pattern Extractor - Identifies recurring patterns in code
"""

import re
from collections import Counter, defaultdict
from typing import Dict, List, Set

class PatternExtractor:
    """
    Extracts and manages code patterns for compression
    """
    
    def __init__(self, min_length: int = 15, min_occurrences: int = 2):
        self.min_length = min_length
        self.min_occurrences = min_occurrences
        self.pattern_cache = {}
        self.extraction_stats = {'patterns_found': 0, 'bytes_saved': 0}
    
    def extract_patterns(self, code: str) -> Dict[str, str]:
        """
        Extract all recurring patterns from code
        """
        if code in self.pattern_cache:
            return self.pattern_cache[code]
        
        patterns = {}
        
        # Extract different types of patterns
        line_patterns = self.extract_line_patterns(code)
        block_patterns = self.extract_block_patterns(code)
        expression_patterns = self.extract_expression_patterns(code)
        
        # Combine all patterns
        patterns.update(line_patterns)
        patterns.update(block_patterns)
        patterns.update(expression_patterns)
        
        # Cache the results
        self.pattern_cache[code] = patterns
        self.extraction_stats['patterns_found'] += len(patterns)
        
        return patterns
    
    def extract_line_patterns(self, code: str) -> Dict[str, str]:
        """Extract patterns from individual lines"""
        lines = [line.strip() for line in code.split('\\n') if line.strip()]
        line_counts = Counter(lines)
        
        patterns = {}
        pattern_id = 1
        
        for line, count in line_counts.items():
            if count >= self.min_occurrences and len(line) >= self.min_length:
                pattern_key = f"LINE_{pattern_id:03d}"
                patterns[pattern_key] = line
                pattern_id += 1
        
        return patterns
    
    def extract_block_patterns(self, code: str) -> Dict[str, str]:
        """Extract patterns from code blocks"""
        # Find function definitions
        function_pattern = r'def\\s+\\w+\\s*\\([^)]*\\):[^\\n]*(?:\\n(?:    |\\t)[^\\n]*)*'
        functions = re.findall(function_pattern, code)
        
        # Find class definitions  
        class_pattern = r'class\\s+\\w+[^:]*:[^\\n]*(?:\\n(?:    |\\t)[^\\n]*)*'
        classes = re.findall(class_pattern, code)
        
        all_blocks = functions + classes
        block_counts = Counter(all_blocks)
        
        patterns = {}
        pattern_id = 1
        
        for block, count in block_counts.items():
            if count >= 2:  # Lower threshold for blocks
                pattern_key = f"BLOCK_{pattern_id:03d}"
                patterns[pattern_key] = block
                pattern_id += 1
        
        return patterns
    
    def extract_expression_patterns(self, code: str) -> Dict[str, str]:
        """Extract patterns from expressions"""
        # Find variable assignments
        assignments = re.findall(r'\\w+\\s*=\\s*[^\\n]+', code)
        expr_counts = Counter(assignments)
        
        patterns = {}
        pattern_id = 1
        
        for expr, count in expr_counts.items():
            if count >= self.min_occurrences and len(expr) >= self.min_length:
                pattern_key = f"EXPR_{pattern_id:03d}"
                patterns[pattern_key] = expr
                pattern_id += 1
        
        return patterns
    
    def apply_patterns(self, code: str, patterns: Dict[str, str]) -> str:
        """Apply patterns to compress code"""
        compressed = code
        
        # Sort by length (longest first for better compression)
        sorted_patterns = sorted(patterns.items(), key=lambda x: len(x[1]), reverse=True)
        
        bytes_saved = 0
        for pattern_id, pattern_text in sorted_patterns:
            if pattern_text in compressed and len(pattern_text) > len(pattern_id):
                occurrences = compressed.count(pattern_text)
                if occurrences >= 2:
                    compressed = compressed.replace(pattern_text, f"@{pattern_id}")
                    bytes_saved += (len(pattern_text) - len(pattern_id)) * occurrences
        
        self.extraction_stats['bytes_saved'] += bytes_saved
        return compressed
    
    def get_stats(self) -> Dict[str, int]:
        """Get extraction statistics"""
        return self.extraction_stats.copy()

def create_pattern_extractor():
    return PatternExtractor()
''',
        
        'syntax_preserving_compressor.py': '''#!/usr/bin/env python3
"""
Syntax Preserving Compressor - Maintains code structure
"""

import ast
import re
from typing import Dict, List, Optional
from dataclasses import dataclass

@dataclass
class SyntaxValidationResult:
    is_valid: bool
    error_message: Optional[str]
    preserved_elements: List[str]

class SyntaxPreservingCompressor:
    """
    Compresses code while maintaining syntactic correctness
    """
    
    def __init__(self, preserve_comments: bool = False):
        self.preserve_comments = preserve_comments
        self.syntax_keywords = ['def', 'class', 'import', 'from', 'if', 'for', 'while', 'try', 'except']
        self.validation_cache = {}
    
    def compress(self, code: str) -> str:
        """
        Compress code while preserving syntax
        """
        # First validate input
        validation = self.validate_syntax(code)
        if not validation.is_valid:
            return self.fallback_compression(code)
        
        # Parse into AST for intelligent compression
        try:
            tree = ast.parse(code)
            preserved_elements = self.extract_syntax_elements(tree)
            compressed = self.apply_syntax_aware_compression(code, preserved_elements)
            
            # Validate compressed result
            if self.validate_syntax(compressed).is_valid:
                return compressed
            else:
                return self.fallback_compression(code)
                
        except SyntaxError:
            return self.fallback_compression(code)
    
    def validate_syntax(self, code: str) -> SyntaxValidationResult:
        """Validate Python syntax"""
        if code in self.validation_cache:
            return self.validation_cache[code]
        
        try:
            ast.parse(code)
            result = SyntaxValidationResult(
                is_valid=True,
                error_message=None,
                preserved_elements=[]
            )
        except SyntaxError as e:
            result = SyntaxValidationResult(
                is_valid=False,
                error_message=str(e),
                preserved_elements=[]
            )
        
        self.validation_cache[code] = result
        return result
    
    def extract_syntax_elements(self, tree) -> Dict[str, List[str]]:
        """Extract key syntax elements from AST"""
        elements = {
            'functions': [],
            'classes': [],
            'imports': [],
            'variables': [],
            'control_structures': []
        }
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                elements['functions'].append(node.name)
            elif isinstance(node, ast.ClassDef):
                elements['classes'].append(node.name)
            elif isinstance(node, ast.Import):
                elements['imports'].extend(alias.name for alias in node.names)
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        elements['variables'].append(target.id)
        
        return elements
    
    def apply_syntax_aware_compression(self, code: str, elements: Dict) -> str:
        """Apply compression while preserving key syntax elements"""
        lines = code.split('\\n')
        compressed_lines = []
        
        for line in lines:
            original_line = line
            line = line.strip()
            
            # Skip empty lines and comments (unless preserving)
            if not line:
                continue
            if line.startswith('#') and not self.preserve_comments:
                continue
            
            # Always preserve syntax-critical lines
            if any(keyword in line for keyword in self.syntax_keywords):
                compressed_lines.append(original_line)
            # Preserve assignments to important variables
            elif any(var in line for var in elements.get('variables', [])):
                compressed_lines.append(original_line)
            # Keep return statements
            elif 'return' in line:
                compressed_lines.append(original_line)
            # Compress other lines
            else:
                if len(line) > 80:
                    compressed_line = line[:77] + '...'
                    compressed_lines.append(compressed_line)
                else:
                    compressed_lines.append(line)
        
        return '\\n'.join(compressed_lines)
    
    def fallback_compression(self, code: str) -> str:
        """Fallback compression for unparseable code"""
        lines = []
        for line in code.split('\\n'):
            line = line.strip()
            if line and not line.startswith('#'):
                if len(line) > 100:
                    line = line[:97] + '...'
                lines.append(line)
        
        return '\\n'.join(lines)
    
    def get_compression_stats(self, original: str, compressed: str) -> Dict[str, float]:
        """Get compression statistics"""
        original_size = len(original)
        compressed_size = len(compressed)
        
        return {
            'original_size': original_size,
            'compressed_size': compressed_size,
            'compression_ratio': original_size / compressed_size if compressed_size > 0 else 1.0,
            'space_saved': (original_size - compressed_size) / original_size * 100
        }

def create_syntax_compressor():
    return SyntaxPreservingCompressor()
'''
    }
    
    print(f"🧪 TESTING IMPROVED COMPRESSION SYSTEM")
    print("=" * 60)
    print(f"Input: {len(test_files)} files")
    total_original = sum(len(content) for content in test_files.values())
    print(f"Original size: {total_original:,} chars")
    
    # Test compression
    framework = ContextAmplificationFramework()
    query = "combine these files into a unified compression system"
    
    amplified = await framework.amplify_context(query, test_files)
    
    print(f"\n📊 COMPRESSION RESULTS:")
    print(f"Files in output: {len(amplified.content_blocks)}")
    print(f"Compressed size: {amplified.amplified_size:,} chars")
    print(f"Estimated tokens: {amplified.amplified_size // 4:,}")
    print(f"Compression factor: {amplified.amplification_factor:.1f}x")
    print(f"Target met: {'✅ YES' if amplified.amplified_size // 4 <= 7500 else '❌ NO'}")
    
    print(f"\n🔍 CODE QUALITY ANALYSIS:")
    print("=" * 60)
    
    # Analyze code quality for LLM consumption
    all_compressed_content = ""
    total_lines = 0
    total_functions = 0
    total_classes = 0
    total_imports = 0
    
    for i, block in enumerate(amplified.content_blocks):
        content = block['compressed']
        all_compressed_content += content + "\\n\\n"
        
        # Count code elements
        lines = len([line for line in content.split('\\n') if line.strip()])
        functions = len(re.findall(r'def\\s+\\w+', content))
        classes = len(re.findall(r'class\\s+\\w+', content))
        imports = len(re.findall(r'(?:import|from)\\s+', content))
        
        total_lines += lines
        total_functions += functions
        total_classes += classes
        total_imports += imports
        
        print(f"📄 {block['id']} ({block['compression_level']}):")
        print(f"   Size: {len(content):,} chars")
        print(f"   Lines: {lines}")
        print(f"   Functions: {functions}")
        print(f"   Classes: {classes}")
        print(f"   Imports: {imports}")
        
        # Show meaningful preview
        preview_lines = [line for line in content.split('\\n')[:5] if line.strip()]
        for preview_line in preview_lines:
            print(f"   > {preview_line[:80]}")
        print()
    
    print(f"📈 OVERALL CODE QUALITY:")
    print(f"Total lines of code: {total_lines}")
    print(f"Total functions: {total_functions}")
    print(f"Total classes: {total_classes}")
    print(f"Total imports: {total_imports}")
    print(f"Code density: {(total_functions + total_classes) / max(total_lines, 1):.2f} definitions per line")
    
    # Check if LLM can combine this code
    has_concrete_implementations = total_functions > 10 and total_classes > 3
    has_imports = total_imports > 5
    has_sufficient_detail = total_lines > 50
    
    combinable_score = sum([has_concrete_implementations, has_imports, has_sufficient_detail])
    
    print(f"\\n🤖 LLM COMBINABILITY ANALYSIS:")
    print(f"Has concrete implementations: {'✅' if has_concrete_implementations else '❌'}")
    print(f"Has imports: {'✅' if has_imports else '❌'}")
    print(f"Has sufficient detail: {'✅' if has_sufficient_detail else '❌'}")
    print(f"Combinability score: {combinable_score}/3")
    
    success = (amplified.amplified_size // 4 <= 7500 and combinable_score >= 2)
    
    return success, amplified.amplified_size // 4, combinable_score

def main():
    print("Testing improved compression system...")
    success, tokens, combinability = asyncio.run(test_improved_compression())
    
    print(f"\\n{'='*60}")
    print(f"IMPROVED COMPRESSION TEST: {'✅ PASSED' if success else '❌ FAILED'}")
    print(f"{'='*60}")
    
    if success:
        print(f"\\n🎉 EXCELLENT RESULTS!")
        print(f"   ✅ Token count: {tokens:,} (under 7.5K limit)")
        print(f"   ✅ Code quality: {combinability}/3 (combinable)")
        print(f"   ✅ LLM will receive actual code, not patterns")
    else:
        print(f"\\n💔 Needs more work:")
        if tokens > 7500:
            print(f"   ❌ Token count: {tokens:,} (over 7.5K limit)")
        if combinability < 2:
            print(f"   ❌ Code quality: {combinability}/3 (not combinable enough)")
    
    return success

if __name__ == "__main__":
    main()
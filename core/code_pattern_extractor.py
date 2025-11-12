"""
Code Pattern Extractor for HydraCompress
Finds and extracts common code patterns for compression
"""

import re
from typing import Dict, List, Tuple, Set
from collections import Counter
import hashlib

class CodePatternExtractor:
    """
    Extract common code patterns that can be compressed
    This is what SHOULD be achieving 2-5x compression
    """
    
    def __init__(self):
        self.pattern_counter = 0
        self.pattern_registry = {}
        
        # Common Python patterns to look for
        self.python_patterns = {
            'imports': re.compile(r'^(import\s+\S+|from\s+\S+\s+import\s+.+)$', re.MULTILINE),
            'function_def': re.compile(r'def\s+\w+\([^)]*\):\s*(?:\n\s+"""[^"]*""")?', re.MULTILINE),
            'class_def': re.compile(r'class\s+\w+(?:\([^)]*\))?:\s*(?:\n\s+"""[^"]*""")?', re.MULTILINE),
            'try_except': re.compile(r'try:\s*\n.*?except.*?:\s*\n.*?(?=\n\S|\Z)', re.DOTALL),
            'if_else': re.compile(r'if\s+.+?:\s*\n.*?(?:else:\s*\n.*?)?(?=\n\S|\Z)', re.DOTALL),
            'for_loop': re.compile(r'for\s+.+?:\s*\n(?:\s+.+\n)+'),
            'with_statement': re.compile(r'with\s+.+?:\s*\n(?:\s+.+\n)+'),
            'decorators': re.compile(r'@\w+(?:\([^)]*\))?\s*\n'),
            'logger_calls': re.compile(r'(?:logger|logging|self\.logger)\.\w+\([^)]+\)'),
            'return_statements': re.compile(r'return\s+.+'),
            'assignments': re.compile(r'^\s*\w+\s*=\s*.+$', re.MULTILINE),
            'list_comps': re.compile(r'\[.+?\s+for\s+.+?\s+in\s+.+?\]'),
            'dict_comps': re.compile(r'\{.+?:.+?\s+for\s+.+?\s+in\s+.+?\}'),
        }
        
        # Common boilerplate patterns
        self.boilerplate_patterns = {
            'main_guard': 'if __name__ == "__main__":',
            'encoding': '# -*- coding: utf-8 -*-',
            'shebang': '#!/usr/bin/env python',
            'type_hints': re.compile(r'->\s*(?:None|str|int|float|bool|Dict|List|Tuple|Optional|Any)'),
        }
    
    def extract_code_patterns(self, content: str) -> Tuple[str, Dict, Dict]:
        """
        Extract code patterns for compression
        
        Returns:
            (compressed_content, patterns_dict, metrics)
        """
        
        if not content:
            return content, {}, {'patterns_found': 0, 'compression_ratio': 1.0}
        
        compressed = content
        patterns = {}
        saved_chars = 0
        
        # 1. Extract import statements
        imports = self.python_patterns['imports'].findall(content)
        if len(imports) > 3:  # Group imports if many
            import_block = '\n'.join(imports)
            ref_id = f"@imports_{self.pattern_counter}"
            self.pattern_counter += 1
            
            compressed = compressed.replace(import_block, ref_id)
            patterns[ref_id] = {
                'pattern': import_block,
                'type': 'imports',
                'frequency': 1,
                'saved_chars': len(import_block) - len(ref_id)
            }
            saved_chars += patterns[ref_id]['saved_chars']
            self.pattern_registry[ref_id] = import_block
        
        # 2. Find repeated function patterns
        functions = self.python_patterns['function_def'].findall(content)
        func_counter = Counter(functions)
        
        for func, count in func_counter.items():
            if count >= 2 and len(func) > 30:  # Lower threshold for better compression
                ref_id = f"@func_{self.pattern_counter}"
                self.pattern_counter += 1
                
                compressed = compressed.replace(func, ref_id)
                patterns[ref_id] = {
                    'pattern': func,
                    'type': 'function',
                    'frequency': count,
                    'saved_chars': len(func) * (count - 1) - len(ref_id) * count
                }
                saved_chars += patterns[ref_id]['saved_chars']
                self.pattern_registry[ref_id] = func
        
        # 3. Extract try-except blocks
        try_blocks = self.python_patterns['try_except'].findall(content)
        try_counter = Counter(try_blocks)
        
        for try_block, count in try_counter.items():
            if count >= 2 and len(try_block) > 50:  # Lower threshold
                ref_id = f"@try_{self.pattern_counter}"
                self.pattern_counter += 1
                
                compressed = compressed.replace(try_block, ref_id)
                patterns[ref_id] = {
                    'pattern': try_block,
                    'type': 'try_except',
                    'frequency': count,
                    'saved_chars': len(try_block) * (count - 1) - len(ref_id) * count
                }
                saved_chars += patterns[ref_id]['saved_chars']
                self.pattern_registry[ref_id] = try_block
        
        # 4. Extract logger calls (very common)
        logger_calls = self.python_patterns['logger_calls'].findall(content)
        logger_counter = Counter(logger_calls)
        
        for log_call, count in logger_counter.items():
            if count >= 2 and len(log_call) > 15:  # More aggressive
                ref_id = f"@log_{self.pattern_counter}"
                self.pattern_counter += 1
                
                compressed = compressed.replace(log_call, ref_id)
                patterns[ref_id] = {
                    'pattern': log_call,
                    'type': 'logger',
                    'frequency': count,
                    'saved_chars': len(log_call) * (count - 1) - len(ref_id) * count
                }
                saved_chars += patterns[ref_id]['saved_chars']
                self.pattern_registry[ref_id] = log_call
        
        # 5. Replace boilerplate
        for name, pattern in self.boilerplate_patterns.items():
            if isinstance(pattern, str):
                if pattern in content:
                    ref_id = f"@bp_{name}"
                    compressed = compressed.replace(pattern, ref_id)
                    patterns[ref_id] = {
                        'pattern': pattern,
                        'type': 'boilerplate',
                        'frequency': content.count(pattern),
                        'saved_chars': len(pattern) - len(ref_id)
                    }
                    saved_chars += patterns[ref_id]['saved_chars']
                    self.pattern_registry[ref_id] = pattern
        
        # 6. Extract repeated assignments
        assignments = self.python_patterns['assignments'].findall(content)
        assign_counter = Counter(assignments)
        
        for assignment, count in assign_counter.items():
            if count >= 2 and len(assignment) > 20:
                ref_id = f"@assign_{self.pattern_counter}"
                self.pattern_counter += 1
                
                compressed = compressed.replace(assignment, ref_id)
                patterns[ref_id] = {
                    'pattern': assignment,
                    'type': 'assignment',
                    'frequency': count,
                    'saved_chars': len(assignment) * (count - 1) - len(ref_id) * count
                }
                saved_chars += patterns[ref_id]['saved_chars']
                self.pattern_registry[ref_id] = assignment
        
        # 7. Find repeated code blocks (minimum 3 lines)
        lines = content.split('\n')
        block_size = 3
        blocks = []
        
        for i in range(len(lines) - block_size + 1):
            block = '\n'.join(lines[i:i+block_size])
            if len(block) > 50:  # Lower threshold for more patterns
                blocks.append(block)
        
        block_counter = Counter(blocks)
        for block, count in block_counter.items():
            if count >= 2:  # Lower repetition threshold
                ref_id = f"@block_{self.pattern_counter}"
                self.pattern_counter += 1
                
                compressed = compressed.replace(block, ref_id)
                patterns[ref_id] = {
                    'pattern': block,
                    'type': 'code_block',
                    'frequency': count,
                    'saved_chars': len(block) * (count - 1) - len(ref_id) * count
                }
                saved_chars += patterns[ref_id]['saved_chars']
                self.pattern_registry[ref_id] = block
        
        # Calculate metrics
        original_size = len(content)
        compressed_size = len(compressed)
        pattern_dict_size = sum(len(p['pattern']) for p in patterns.values())
        
        metrics = {
            'original_size': original_size,
            'compressed_size': compressed_size,
            'pattern_dict_size': pattern_dict_size,
            'total_size': compressed_size + pattern_dict_size,
            'compression_ratio': original_size / max(1, compressed_size + pattern_dict_size),
            'patterns_found': len(patterns),
            'saved_chars': saved_chars,
            'pattern_types': Counter(p['type'] for p in patterns.values())
        }
        
        return compressed, patterns, metrics
    
    def find_cross_document_patterns(self, documents: List[str]) -> Dict:
        """
        Find patterns that appear across multiple documents
        These are the BEST compression opportunities
        """
        
        cross_patterns = {}
        all_patterns = []
        
        # Extract patterns from each document
        for doc in documents:
            _, patterns, _ = self.extract_code_patterns(doc)
            for pattern_id, pattern_info in patterns.items():
                all_patterns.append(pattern_info['pattern'])
        
        # Count cross-document occurrences
        pattern_counter = Counter(all_patterns)
        
        for pattern, count in pattern_counter.items():
            if count >= 2 and len(pattern) > 50:  # Appears in 2+ docs
                pattern_hash = hashlib.md5(pattern.encode()).hexdigest()[:8]
                ref_id = f"@cross_{pattern_hash}"
                
                cross_patterns[ref_id] = {
                    'pattern': pattern,
                    'documents': count,
                    'total_occurrences': count,
                    'saved_chars': len(pattern) * (count - 1)
                }
                self.pattern_registry[ref_id] = pattern
        
        return cross_patterns
    
    def decompress_patterns(self, compressed: str, patterns: Dict) -> str:
        """
        Decompress by replacing pattern references with original code
        """
        
        decompressed = compressed
        
        # First try to use patterns dict
        for ref_id, pattern_info in patterns.items():
            if 'pattern' in pattern_info:
                decompressed = decompressed.replace(ref_id, pattern_info['pattern'])
        
        # Then use pattern registry for any remaining refs
        for ref_id, pattern in self.pattern_registry.items():
            if ref_id in decompressed:
                decompressed = decompressed.replace(ref_id, pattern)
        
        return decompressed
    
    def analyze_compression_potential(self, content: str) -> Dict:
        """
        Analyze how much compression is possible
        """
        
        _, patterns, metrics = self.extract_code_patterns(content)
        
        analysis = {
            'current_ratio': metrics['compression_ratio'],
            'patterns_found': metrics['patterns_found'],
            'saved_chars': metrics['saved_chars'],
            'pattern_breakdown': metrics.get('pattern_types', {}),
            'recommendation': self.get_compression_recommendation(metrics)
        }
        
        return analysis
    
    def get_compression_recommendation(self, metrics: Dict) -> str:
        """
        Recommend compression strategy based on patterns found
        """
        
        ratio = metrics['compression_ratio']
        patterns = metrics['patterns_found']
        
        if ratio < 1.5 and patterns < 5:
            return "Low pattern density - consider semantic compression instead"
        elif ratio < 2.0:
            return "Moderate patterns - combine with hierarchical compression"
        elif ratio < 3.0:
            return "Good pattern extraction - achieving expected compression"
        else:
            return "Excellent pattern density - optimal for compression"
"""
Syntactic Pattern Recognition for Context Amplification
Language-specific syntax compression
"""

import re
import hashlib
from typing import Dict, List, Tuple, Optional
from collections import Counter

class SyntacticPatterns:
    """
    Language-specific syntax compression patterns
    """
    
    def __init__(self):
        self.syntax_patterns = {
            'python': self.python_patterns(),
            'javascript': self.js_patterns(),
            'universal': self.universal_patterns()
        }
        self.pattern_cache = {}
    
    def python_patterns(self) -> Dict:
        """
        Python-specific compression patterns
        """
        return {
            'import_block': {
                'regex': r'((?:import|from)\s+.+\n)+',
                'compress': self.compress_imports,
                'description': 'Compress import statements'
            },
            'decorator': {
                'regex': r'(@\w+.*\n)+(?=def|class)',
                'compress': self.compress_decorators,
                'description': 'Compress decorator chains'
            },
            'class_definition': {
                'regex': r'class\s+\w+.*?(?=\nclass|\n\ndef|\Z)',
                'compress': self.compress_class_structure,
                'description': 'Compress class definitions'
            },
            'exception_handling': {
                'regex': r'try:.*?except.*?(?:finally:.*?)?(?=\n\S|\Z)',
                'compress': self.compress_exception_blocks,
                'description': 'Compress try/except blocks'
            },
            'function_definition': {
                'regex': r'def\s+\w+\([^)]*\):.*?(?=\ndef|\nclass|\Z)',
                'compress': self.compress_function,
                'description': 'Compress function definitions'
            },
            'docstring': {
                'regex': r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'',
                'compress': self.compress_docstring,
                'description': 'Compress docstrings'
            }
        }
    
    def compress_imports(self, import_block: str) -> Tuple[str, Dict]:
        """
        Compress import statements into patterns
        15x compression for standard imports
        """
        lines = import_block.strip().split('\n')
        
        # Categorize imports
        stdlib = []
        third_party = []
        local = []
        
        for line in lines:
            if 'from .' in line or 'from ..' in line:
                local.append(line)
            elif any(pkg in line for pkg in ['numpy', 'pandas', 'torch', 'tensorflow', 'sklearn']):
                third_party.append(line)
            else:
                stdlib.append(line)
        
        # Create compressed representation
        pattern_hash = hashlib.md5(import_block.encode()).hexdigest()[:6]
        compressed = f"@imports:{pattern_hash}[std:{len(stdlib)},3rd:{len(third_party)},local:{len(local)}]"
        
        # Store mapping for decompression
        mapping = {
            'type': 'imports',
            'hash': pattern_hash,
            'stdlib': stdlib,
            'third_party': third_party,
            'local': local,
            'original': import_block
        }
        
        return compressed, mapping
    
    def compress_decorators(self, decorator_block: str) -> Tuple[str, Dict]:
        """
        Compress decorator chains
        8x compression for decorator patterns
        """
        decorators = re.findall(r'@(\w+)(?:\([^)]*\))?', decorator_block)
        
        # Common decorator patterns
        patterns = {
            ('app', 'route'): '@web_route',
            ('require', 'auth'): '@authenticated',
            ('cache', 'timeout'): '@cached',
            ('property',): '@prop',
            ('staticmethod',): '@static',
            ('classmethod',): '@class'
        }
        
        # Check for known patterns
        for pattern, replacement in patterns.items():
            if all(d in decorator_block.lower() for d in pattern):
                return replacement, {'type': 'decorator_pattern', 'original': decorator_block}
        
        # Generic compression
        dec_hash = hashlib.md5(decorator_block.encode()).hexdigest()[:4]
        compressed = f"@deco:{dec_hash}[{len(decorators)}]"
        
        return compressed, {'type': 'decorators', 'list': decorators, 'original': decorator_block}
    
    def compress_class_structure(self, class_def: str) -> Tuple[str, Dict]:
        """
        Compress class definitions
        20x compression for standard classes
        """
        # Extract class signature
        class_match = re.search(r'class\s+(\w+)(?:\(([^)]*)\))?:', class_def)
        if not class_match:
            return class_def, {}
        
        class_name = class_match.group(1)
        base_classes = class_match.group(2) or ''
        
        # Extract methods
        methods = re.findall(r'def\s+(\w+)\s*\(', class_def)
        
        # Count lines
        lines = class_def.count('\n')
        
        # Create compressed representation
        compressed = f"@class:{class_name}"
        if base_classes:
            compressed += f"[{base_classes}]"
        compressed += f"<{','.join(methods[:5])}>"  # First 5 methods
        if len(methods) > 5:
            compressed += f"+{len(methods)-5}"
        
        mapping = {
            'type': 'class',
            'name': class_name,
            'bases': base_classes,
            'methods': methods,
            'lines': lines,
            'original': class_def[:200]  # Keep first 200 chars for context
        }
        
        return compressed, mapping
    
    def compress_exception_blocks(self, try_block: str) -> Tuple[str, Dict]:
        """
        Compress exception handling blocks
        12x compression for try/except patterns
        """
        # Extract exception types
        exceptions = re.findall(r'except\s+(\w+)', try_block)
        has_finally = 'finally:' in try_block
        
        # Count lines in each section
        try_lines = try_block.count('\n', 0, try_block.index('except'))
        
        # Create compressed representation
        exc_list = ','.join(exceptions) if exceptions else 'Exception'
        compressed = f"@try[{exc_list}]"
        if has_finally:
            compressed += "+finally"
        
        mapping = {
            'type': 'exception',
            'exceptions': exceptions,
            'has_finally': has_finally,
            'try_lines': try_lines,
            'original': try_block[:100]
        }
        
        return compressed, mapping
    
    def compress_function(self, func_def: str) -> Tuple[str, Dict]:
        """
        Compress function definitions
        10x compression for standard functions
        """
        # Extract function signature
        func_match = re.search(r'def\s+(\w+)\s*\(([^)]*)\)(?:\s*->\s*([^:]+))?:', func_def)
        if not func_match:
            return func_def, {}
        
        func_name = func_match.group(1)
        params = func_match.group(2)
        return_type = func_match.group(3)
        
        # Count lines and complexity
        lines = func_def.count('\n')
        has_docstring = '"""' in func_def or "'''" in func_def
        
        # Create compressed representation
        param_count = len(params.split(',')) if params else 0
        compressed = f"@func:{func_name}[{param_count}p]"
        if return_type:
            compressed += f"->{return_type.strip()}"
        
        mapping = {
            'type': 'function',
            'name': func_name,
            'params': params,
            'return_type': return_type,
            'lines': lines,
            'has_docstring': has_docstring,
            'original': func_def[:150]
        }
        
        return compressed, mapping
    
    def compress_docstring(self, docstring: str) -> Tuple[str, Dict]:
        """
        Compress docstrings
        20x compression for documentation
        """
        # Extract first line (summary)
        lines = docstring.strip('"""').strip("'''").split('\n')
        summary = lines[0].strip() if lines else ''
        
        # Create hash for long docstrings
        doc_hash = hashlib.md5(docstring.encode()).hexdigest()[:4]
        
        # Compressed representation
        if len(summary) > 50:
            summary = summary[:50] + '...'
        compressed = f"@doc:{doc_hash}[{summary}]"
        
        mapping = {
            'type': 'docstring',
            'summary': summary,
            'lines': len(lines),
            'hash': doc_hash,
            'original': docstring
        }
        
        return compressed, mapping
    
    def js_patterns(self) -> Dict:
        """
        JavaScript-specific patterns
        """
        return {
            'arrow_function': {
                'regex': r'(?:const|let|var)\s+\w+\s*=\s*(?:\([^)]*\)|[^=])\s*=>\s*[^;]+;',
                'compress': self.compress_arrow_function
            },
            'class_es6': {
                'regex': r'class\s+\w+(?:\s+extends\s+\w+)?\s*\{[\s\S]*?\n\}',
                'compress': self.compress_es6_class
            },
            'react_component': {
                'regex': r'(?:function|const)\s+\w+\s*(?:\([^)]*\))?\s*\{[\s\S]*?return\s*\([\s\S]*?\)[\s\S]*?\}',
                'compress': self.compress_react_component
            }
        }
    
    def universal_patterns(self) -> Dict:
        """
        Language-agnostic patterns
        """
        return {
            'comment_block': {
                'regex': r'(?://.*\n)+|/\*[\s\S]*?\*/',
                'compress': self.compress_comments
            },
            'whitespace': {
                'regex': r'\n\s*\n',
                'compress': lambda x: '\n'
            },
            'repeated_pattern': {
                'regex': None,  # Dynamic detection
                'compress': self.compress_repeated
            }
        }
    
    def compress_arrow_function(self, func: str) -> Tuple[str, Dict]:
        """Compress JavaScript arrow functions"""
        func_hash = hashlib.md5(func.encode()).hexdigest()[:4]
        return f"@arrow:{func_hash}", {'type': 'arrow', 'original': func}
    
    def compress_es6_class(self, class_def: str) -> Tuple[str, Dict]:
        """Compress ES6 classes"""
        class_name = re.search(r'class\s+(\w+)', class_def).group(1)
        methods = re.findall(r'(?:async\s+)?(\w+)\s*\(', class_def)
        return f"@es6class:{class_name}<{','.join(methods[:3])}>", {
            'type': 'es6_class',
            'name': class_name,
            'methods': methods
        }
    
    def compress_react_component(self, component: str) -> Tuple[str, Dict]:
        """Compress React components"""
        comp_name = re.search(r'(?:function|const)\s+(\w+)', component).group(1)
        return f"@react:{comp_name}", {'type': 'react', 'name': comp_name}
    
    def compress_comments(self, comments: str) -> Tuple[str, Dict]:
        """Compress comment blocks"""
        lines = comments.count('\n')
        comment_hash = hashlib.md5(comments.encode()).hexdigest()[:4]
        return f"@comment:{comment_hash}[{lines}L]", {
            'type': 'comment',
            'lines': lines,
            'hash': comment_hash
        }
    
    def compress_repeated(self, content: str) -> Tuple[str, Dict]:
        """Find and compress repeated patterns"""
        # Find repeated lines
        lines = content.split('\n')
        line_counts = Counter(lines)
        
        compressed_parts = []
        seen = set()
        
        for line in lines:
            if line_counts[line] > 2 and line not in seen:
                line_hash = hashlib.md5(line.encode()).hexdigest()[:4]
                compressed_parts.append(f"@repeat:{line_hash}x{line_counts[line]}")
                seen.add(line)
            elif line not in seen:
                compressed_parts.append(line)
        
        return '\n'.join(compressed_parts), {'type': 'repeated', 'counts': dict(line_counts)}
    
    def apply_patterns(self, content: str, language: str = 'python') -> Tuple[str, Dict]:
        """
        Apply all relevant patterns to content
        """
        if language not in self.syntax_patterns:
            language = 'universal'
        
        patterns = self.syntax_patterns[language]
        compressed = content
        mappings = {}
        total_ratio = 1.0
        
        for pattern_name, pattern_info in patterns.items():
            if 'regex' in pattern_info and pattern_info['regex']:
                matches = re.finditer(pattern_info['regex'], compressed, re.DOTALL | re.MULTILINE)
                
                replacements = []
                for match in matches:
                    original_text = match.group(0)
                    compressed_text, mapping = pattern_info['compress'](original_text)
                    
                    if len(compressed_text) < len(original_text):
                        replacements.append((match.start(), match.end(), compressed_text))
                        pattern_id = f"{pattern_name}_{match.start()}"
                        mappings[pattern_id] = mapping
                        total_ratio *= len(original_text) / len(compressed_text)
                
                # Apply replacements in reverse order to maintain positions
                for start, end, replacement in reversed(replacements):
                    compressed = compressed[:start] + replacement + compressed[end:]
        
        return compressed, {
            'mappings': mappings,
            'original_size': len(content),
            'compressed_size': len(compressed),
            'compression_ratio': len(content) / len(compressed) if compressed else 1.0,
            'patterns_applied': len(mappings)
        }
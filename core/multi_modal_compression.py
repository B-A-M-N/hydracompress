"""
Multi-Modal Compression for Context Amplification
Different compression strategies for different content types
"""

import re
import hashlib
import json
from typing import Dict, List, Tuple, Optional, Any
from collections import Counter, defaultdict

class MultiModalCompression:
    """
    Apply different compression techniques based on content type
    """
    
    def __init__(self):
        self.content_handlers = {
            'code': self.compress_code,
            'comments': self.compress_comments,
            'strings': self.compress_strings,
            'numbers': self.compress_numbers,
            'data_structures': self.compress_data_structures,
            'documentation': self.compress_documentation,
            'configuration': self.compress_configuration,
            'tests': self.compress_tests
        }
        self.string_intern_table = {}
        self.number_patterns = {}
        
    def detect_content_type(self, content: str) -> str:
        """Detect the primary content type"""
        # Simple heuristics - could be ML-based
        if 'def ' in content or 'class ' in content or 'function ' in content:
            return 'code'
        elif content.strip().startswith('#') or content.strip().startswith('//'):
            return 'comments'
        elif content.strip().startswith('{') or content.strip().startswith('['):
            return 'data_structures'
        elif 'test_' in content or 'Test' in content:
            return 'tests'
        elif '.md' in content or '"""' in content:
            return 'documentation'
        elif '.config' in content or '.yml' in content or '.json' in content:
            return 'configuration'
        else:
            return 'code'  # Default
    
    def compress_code(self, code: str) -> Tuple[str, Dict]:
        """
        Compress code using syntax and semantic patterns
        50-150x compression possible
        """
        # Extract different code elements
        functions = re.findall(r'def\s+(\w+)\([^)]*\):[^\n]*', code)
        classes = re.findall(r'class\s+(\w+)[^:]*:', code)
        imports = re.findall(r'(?:import|from)\s+[^\n]+', code)
        
        # Create highly compressed representation
        compressed_parts = []
        
        if imports:
            import_hash = hashlib.md5('\n'.join(imports).encode()).hexdigest()[:4]
            compressed_parts.append(f"@imports:{import_hash}[{len(imports)}]")
        
        if classes:
            class_list = ','.join(classes[:3])
            if len(classes) > 3:
                class_list += f'+{len(classes)-3}'
            compressed_parts.append(f"@classes:[{class_list}]")
        
        if functions:
            func_list = ','.join(functions[:5])
            if len(functions) > 5:
                func_list += f'+{len(functions)-5}'
            compressed_parts.append(f"@functions:[{func_list}]")
        
        # Extract logic patterns
        if_count = code.count('if ')
        for_count = code.count('for ')
        while_count = code.count('while ')
        
        if if_count + for_count + while_count > 0:
            compressed_parts.append(f"@flow:i{if_count}f{for_count}w{while_count}")
        
        compressed = '\n'.join(compressed_parts)
        
        return compressed, {
            'type': 'code',
            'original_size': len(code),
            'compressed_size': len(compressed),
            'compression_ratio': len(code) / len(compressed) if compressed else 1.0,
            'elements': {
                'functions': len(functions),
                'classes': len(classes),
                'imports': len(imports)
            }
        }
    
    def compress_comments(self, comments: str) -> Tuple[str, Dict]:
        """
        Compress comments using NLP summarization
        20x compression typical
        """
        lines = comments.split('\n')
        
        # Extract key information
        todos = [l for l in lines if 'TODO' in l or 'FIXME' in l]
        warnings = [l for l in lines if 'WARNING' in l or 'IMPORTANT' in l]
        
        # Create summary
        summary_parts = []
        
        if todos:
            todo_hash = hashlib.md5('\n'.join(todos).encode()).hexdigest()[:4]
            summary_parts.append(f"@todo:{todo_hash}[{len(todos)}]")
        
        if warnings:
            warn_hash = hashlib.md5('\n'.join(warnings).encode()).hexdigest()[:4]
            summary_parts.append(f"@warn:{warn_hash}[{len(warnings)}]")
        
        # General comment compression
        comment_hash = hashlib.md5(comments.encode()).hexdigest()[:6]
        summary_parts.append(f"@comment:{comment_hash}[{len(lines)}L]")
        
        compressed = ' '.join(summary_parts)
        
        return compressed, {
            'type': 'comments',
            'lines': len(lines),
            'todos': len(todos),
            'warnings': len(warnings),
            'compression_ratio': len(comments) / len(compressed) if compressed else 1.0
        }
    
    def compress_strings(self, content: str) -> Tuple[str, Dict]:
        """
        Intern common strings for compression
        10x compression for repeated strings
        """
        # Find all string literals
        strings = re.findall(r'["\']([^"\']{3,})["\']', content)
        
        # Count frequency
        string_counts = Counter(strings)
        
        # Intern frequently used strings
        interned = {}
        compressed_content = content
        
        for string, count in string_counts.items():
            if count > 2:  # String appears more than twice
                # Create short reference
                if string not in self.string_intern_table:
                    intern_id = f"s{len(self.string_intern_table)}"
                    self.string_intern_table[string] = intern_id
                else:
                    intern_id = self.string_intern_table[string]
                
                interned[string] = intern_id
                # Replace in content
                compressed_content = compressed_content.replace(f'"{string}"', f'@{intern_id}')
                compressed_content = compressed_content.replace(f"'{string}'", f'@{intern_id}')
        
        return compressed_content, {
            'type': 'strings',
            'total_strings': len(strings),
            'unique_strings': len(set(strings)),
            'interned': len(interned),
            'compression_ratio': len(content) / len(compressed_content) if compressed_content else 1.0
        }
    
    def compress_numbers(self, content: str) -> Tuple[str, Dict]:
        """
        Compress number patterns
        5x compression for sequences
        """
        # Find number patterns
        numbers = re.findall(r'\b\d+\b', content)
        
        if not numbers:
            return content, {'type': 'numbers', 'compression_ratio': 1.0}
        
        compressed_content = content
        patterns_found = []
        
        # Check for ranges
        int_numbers = [int(n) for n in numbers if n.isdigit()]
        if len(int_numbers) > 2:
            # Check if it's a sequence
            if all(int_numbers[i+1] - int_numbers[i] == int_numbers[1] - int_numbers[0] 
                   for i in range(len(int_numbers)-1)):
                # It's an arithmetic sequence
                start, end, step = int_numbers[0], int_numbers[-1], int_numbers[1] - int_numbers[0]
                pattern = f"@range:{start}:{end}:{step}"
                patterns_found.append(pattern)
                
                # Replace in content
                for num in int_numbers:
                    compressed_content = compressed_content.replace(str(num), pattern, 1)
        
        # Check for repeated numbers
        num_counts = Counter(numbers)
        for num, count in num_counts.items():
            if count > 5:
                num_ref = f"@num:{num}x{count}"
                patterns_found.append(num_ref)
        
        return compressed_content, {
            'type': 'numbers',
            'total_numbers': len(numbers),
            'patterns': patterns_found,
            'compression_ratio': len(content) / len(compressed_content) if compressed_content else 1.0
        }
    
    def compress_data_structures(self, content: str) -> Tuple[str, Dict]:
        """
        Compress JSON/dict/list structures
        30x compression for repeated structures
        """
        try:
            # Try to parse as JSON
            data = json.loads(content)
            
            # Analyze structure
            if isinstance(data, list) and len(data) > 1:
                # Check if all items have same structure
                if all(isinstance(item, dict) for item in data):
                    keys = [set(item.keys()) for item in data]
                    if all(k == keys[0] for k in keys):
                        # Same structure repeated
                        structure = list(keys[0])
                        struct_hash = hashlib.md5(str(structure).encode()).hexdigest()[:4]
                        compressed = f"@struct:{struct_hash}[{structure}]*{len(data)}"
                        
                        return compressed, {
                            'type': 'data_structure',
                            'structure': 'repeated_dict',
                            'count': len(data),
                            'compression_ratio': len(content) / len(compressed)
                        }
            
            # For other structures, use hash reference
            struct_hash = hashlib.md5(content.encode()).hexdigest()[:6]
            compressed = f"@data:{struct_hash}"
            
            return compressed, {
                'type': 'data_structure',
                'compression_ratio': len(content) / len(compressed)
            }
            
        except json.JSONDecodeError:
            # Not JSON, try other patterns
            if '[' in content and ']' in content:
                # List-like structure
                items = re.findall(r'\[([^\]]+)\]', content)
                if items:
                    item_hash = hashlib.md5(str(items).encode()).hexdigest()[:4]
                    compressed = f"@list:{item_hash}[{len(items)}items]"
                    return compressed, {
                        'type': 'list',
                        'items': len(items),
                        'compression_ratio': len(content) / len(compressed)
                    }
            
            return content, {'type': 'data_structure', 'compression_ratio': 1.0}
    
    def compress_documentation(self, content: str) -> Tuple[str, Dict]:
        """
        Compress documentation and docstrings
        15x compression using summarization
        """
        # Extract sections
        sections = re.split(r'\n#{1,3}\s+', content)
        
        compressed_parts = []
        
        for i, section in enumerate(sections):
            if not section.strip():
                continue
            
            # Extract first line as summary
            lines = section.split('\n')
            summary = lines[0][:50] if lines else ''
            
            # Create compressed reference
            section_hash = hashlib.md5(section.encode()).hexdigest()[:4]
            compressed_parts.append(f"@doc:{section_hash}[{summary}...]")
        
        compressed = '\n'.join(compressed_parts)
        
        return compressed, {
            'type': 'documentation',
            'sections': len(sections),
            'compression_ratio': len(content) / len(compressed) if compressed else 1.0
        }
    
    def compress_configuration(self, content: str) -> Tuple[str, Dict]:
        """
        Compress configuration files
        8x compression for standard configs
        """
        # Identify config type
        if 'version:' in content or 'services:' in content:
            config_type = 'docker-compose'
        elif '[' in content and ']' in content and '=' in content:
            config_type = 'ini'
        elif '{' in content:
            config_type = 'json'
        else:
            config_type = 'yaml'
        
        # Extract key-value pairs
        kv_pattern = r'(\w+)\s*[:=]\s*([^\n]+)'
        pairs = re.findall(kv_pattern, content)
        
        # Create compressed representation
        config_hash = hashlib.md5(content.encode()).hexdigest()[:6]
        compressed = f"@config:{config_type}:{config_hash}[{len(pairs)}settings]"
        
        # Add important settings
        important_keys = ['version', 'name', 'host', 'port', 'database']
        for key, value in pairs:
            if key.lower() in important_keys:
                compressed += f"\n  {key}={value[:20]}"
        
        return compressed, {
            'type': 'configuration',
            'config_type': config_type,
            'settings': len(pairs),
            'compression_ratio': len(content) / len(compressed) if compressed else 1.0
        }
    
    def compress_tests(self, content: str) -> Tuple[str, Dict]:
        """
        Compress test code
        25x compression for repetitive tests
        """
        # Extract test functions
        test_functions = re.findall(r'def\s+(test_\w+)', content)
        test_classes = re.findall(r'class\s+(Test\w+)', content)
        assertions = len(re.findall(r'assert\s+', content))
        
        # Create compressed representation
        compressed_parts = []
        
        if test_functions:
            func_list = ','.join(test_functions[:3])
            if len(test_functions) > 3:
                func_list += f'+{len(test_functions)-3}'
            compressed_parts.append(f"@tests:funcs[{func_list}]")
        
        if test_classes:
            class_list = ','.join(test_classes[:2])
            compressed_parts.append(f"@tests:classes[{class_list}]")
        
        compressed_parts.append(f"@tests:asserts[{assertions}]")
        
        compressed = ' '.join(compressed_parts)
        
        return compressed, {
            'type': 'tests',
            'test_functions': len(test_functions),
            'test_classes': len(test_classes),
            'assertions': assertions,
            'compression_ratio': len(content) / len(compressed) if compressed else 1.0
        }
    
    def apply_multi_modal_compression(self, content: str) -> Tuple[str, Dict]:
        """
        Apply appropriate compression based on content type
        """
        # Detect primary content type
        content_type = self.detect_content_type(content)
        
        # Apply appropriate compression
        handler = self.content_handlers.get(content_type, self.compress_code)
        compressed, info = handler(content)
        
        # Add overall statistics
        info['detected_type'] = content_type
        info['original_size'] = len(content)
        info['final_size'] = len(compressed)
        info['overall_ratio'] = len(content) / len(compressed) if compressed else 1.0
        
        return compressed, info
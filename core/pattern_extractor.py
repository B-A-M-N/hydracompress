import hashlib
import re
from typing import Dict, List, Tuple, Optional
from collections import Counter
import json

class PatternExtractor:
    """Find and extract repetitive patterns for first-level compression"""
    
    def __init__(self):
        self.pattern_dict = {}
        self.pattern_counter = 0
        self.pattern_frequency = Counter()
        
    def extract_patterns(self, code: str) -> Tuple[str, Dict]:
        """Extract and replace repetitive code blocks"""
        patterns = {
            'imports': r'((?:import .+|from .+ import .+)(?:\n|$))',
            'function_defs': r'(def \w+\([^)]*\):)',
            'class_defs': r'(class \w+.*?:)',
            'try_except': r'(try:.*?except.*?:.*?(?=\n\S|\Z))',
            'docstrings': r'(""".*?"""|\'\'\'.*?\'\'\')',
            'decorators': r'(@\w+.*?)(?=\n)',
            'list_comp': r'(\[.+for .+ in .+\])',
            'dict_comp': r'(\{.+for .+ in .+\})',
            'lambda_func': r'(lambda\s+[^:]+:[^,\n]+)',
            'with_blocks': r'(with\s+.+\s+as\s+\w+:)',
        }
        
        compressed = code
        extraction_map = {}
        
        for pattern_type, regex in patterns.items():
            matches = list(re.finditer(regex, code, re.DOTALL | re.MULTILINE))
            
            for match in matches:
                content = match.group(0)
                content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
                
                # Track frequency
                self.pattern_frequency[content] += 1
                
                # Only compress if pattern appears multiple times or is large
                if self.pattern_frequency[content] > 1 or len(content) > 50:
                    if content in self.pattern_dict.values():
                        # Find existing pattern ID
                        pattern_id = [k for k, v in self.pattern_dict.items() if v == content][0]
                    else:
                        # Create new pattern ID
                        pattern_id = f"@{pattern_type}:{content_hash}"
                        self.pattern_dict[pattern_id] = content
                        extraction_map[pattern_id] = {
                            'type': pattern_type,
                            'content': content,
                            'hash': content_hash,
                            'frequency': self.pattern_frequency[content]
                        }
                    
                    # Replace with pattern reference
                    compressed = compressed.replace(content, pattern_id, 1)
        
        return compressed, extraction_map
    
    def extract_variable_patterns(self, code: str) -> Tuple[str, Dict]:
        """Extract patterns with variable parts"""
        compressed = code
        variable_patterns = {}
        
        # Function calls with similar structure
        func_call_pattern = r'(\w+)\((.*?)\)'
        func_calls = re.finditer(func_call_pattern, code)
        
        call_groups = {}
        for match in func_calls:
            func_name = match.group(1)
            args = match.group(2)
            
            if func_name not in call_groups:
                call_groups[func_name] = []
            call_groups[func_name].append(match.group(0))
        
        # Compress repeated function calls
        for func_name, calls in call_groups.items():
            if len(calls) > 3:  # More than 3 calls to same function
                pattern_id = f"@func_pattern:{func_name}"
                variable_patterns[pattern_id] = {
                    'function': func_name,
                    'calls': calls
                }
                
                # Replace with parameterized pattern
                for i, call in enumerate(calls):
                    param_ref = f"{pattern_id}[{i}]"
                    compressed = compressed.replace(call, param_ref, 1)
        
        return compressed, variable_patterns
    
    def extract_structural_patterns(self, code: str) -> Tuple[str, Dict]:
        """Extract higher-level structural patterns"""
        structural_patterns = {}
        compressed = code
        
        # Common code structures
        structures = {
            'getter_setter': r'def get_(\w+)\(self\):.*?return self\.(\w+).*?def set_\1\(self.*?\):.*?self\.\2',
            'error_handling': r'try:.*?except\s+\w+.*?:.*?(?:finally:.*?)?',
            'validation': r'if not .*?:.*?raise .*?Error',
            'initialization': r'def __init__\(self.*?\):.*?(?:self\.\w+\s*=.*?\n)+',
        }
        
        for struct_type, pattern in structures.items():
            matches = re.finditer(pattern, code, re.DOTALL)
            
            for i, match in enumerate(matches):
                content = match.group(0)
                struct_id = f"@struct:{struct_type}_{i}"
                structural_patterns[struct_id] = content
                compressed = compressed.replace(content, struct_id)
        
        return compressed, structural_patterns
    
    def detect_boilerplate(self, code: str) -> List[str]:
        """Detect boilerplate code that can be aggressively compressed"""
        boilerplate_patterns = [
            r'#\s*-+.*?-+',  # Comment separators
            r'#\s*TODO:.*',  # TODO comments
            r'#\s*FIXME:.*',  # FIXME comments
            r'print\([\'"]debug:.*?\)',  # Debug prints
            r'console\.log\(.*?\)',  # Console logs
            r'logger\.\w+\(.*?\)',  # Logging statements
            r'assert\s+.*',  # Assertions
            r'pass\s*$',  # Pass statements
        ]
        
        boilerplate = []
        for pattern in boilerplate_patterns:
            matches = re.findall(pattern, code, re.MULTILINE)
            boilerplate.extend(matches)
        
        return boilerplate
    
    def calculate_compression_stats(self, original: str, compressed: str) -> Dict:
        """Calculate compression statistics"""
        return {
            'original_size': len(original),
            'compressed_size': len(compressed),
            'pattern_count': len(self.pattern_dict),
            'unique_patterns': len(set(self.pattern_dict.values())),
            'compression_ratio': len(original) / len(compressed) if compressed else 0,
            'space_saved': len(original) - len(compressed),
            'pattern_frequency': dict(self.pattern_frequency.most_common(10))
        }
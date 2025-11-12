"""
Semantic Deduplication for Context Amplification
Identify and compress semantically equivalent code
"""

import hashlib
import numpy as np
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
import re

class SemanticDeduplication:
    """
    Identify and compress semantically equivalent code patterns
    """
    
    def __init__(self, similarity_threshold: float = 0.85):
        self.semantic_cache = {}
        self.similarity_threshold = similarity_threshold
        self.equivalence_patterns = self.load_equivalence_patterns()
        self.function_signatures = {}
        
    def load_equivalence_patterns(self) -> Dict:
        """
        Load patterns that are semantically equivalent
        """
        return {
            'getters': {
                'patterns': [
                    r'def get_(\w+)\(.*?\):\s*return\s+self\.(\w+)',
                    r'def fetch_(\w+)\(.*?\):\s*return\s+self\.(\w+)',
                    r'def retrieve_(\w+)\(.*?\):\s*return\s+self\.(\w+)',
                    r'@property\s+def\s+(\w+)\(.*?\):\s*return\s+self\._(\w+)'
                ],
                'canonical': '@getter:{name}',
                'compression': '4x'
            },
            'setters': {
                'patterns': [
                    r'def set_(\w+)\(.*?,\s*(\w+)\):\s*self\.(\w+)\s*=\s*\2',
                    r'def update_(\w+)\(.*?,\s*(\w+)\):\s*self\.(\w+)\s*=\s*\2',
                    r'@(\w+)\.setter\s+def\s+\1\(.*?,\s*value\):\s*self\._\1\s*=\s*value'
                ],
                'canonical': '@setter:{name}',
                'compression': '4x'
            },
            'validation': {
                'patterns': [
                    r'if\s+not\s+(\w+):\s*raise\s+ValueError',
                    r'if\s+(\w+)\s+is\s+None:\s*raise\s+ValueError',
                    r'assert\s+(\w+),\s*["\'].*?["\']',
                    r'if\s+not\s+isinstance\((\w+),.*?\):\s*raise\s+TypeError'
                ],
                'canonical': '@validate:{var}',
                'compression': '5x'
            },
            'null_checks': {
                'patterns': [
                    r'if\s+(\w+)\s+is\s+None:\s*return\s+None',
                    r'if\s+not\s+(\w+):\s*return\s+None',
                    r'return\s+(\w+)\s+if\s+\1\s+else\s+None'
                ],
                'canonical': '@null_check:{var}',
                'compression': '3x'
            },
            'error_handling': {
                'patterns': [
                    r'try:.*?except\s+Exception\s+as\s+e:\s*log.*?raise',
                    r'try:.*?except:.*?pass',
                    r'try:.*?except\s+\w+Error:.*?return\s+None'
                ],
                'canonical': '@error_handler:{type}',
                'compression': '6x'
            }
        }
    
    def find_equivalent_functions(self, functions: List[str]) -> Dict:
        """
        Find semantically equivalent functions
        Returns clusters of equivalent functions
        """
        clusters = defaultdict(list)
        
        for func in functions:
            # Extract function signature
            signature = self.extract_signature(func)
            
            # Check against known equivalence patterns
            for pattern_type, pattern_info in self.equivalence_patterns.items():
                for pattern in pattern_info['patterns']:
                    if re.search(pattern, func, re.DOTALL):
                        clusters[pattern_type].append({
                            'function': func,
                            'signature': signature,
                            'pattern': pattern
                        })
                        break
        
        # Compress clusters
        compressed_clusters = {}
        for cluster_type, cluster_functions in clusters.items():
            if len(cluster_functions) > 1:
                # Multiple functions match same pattern - high compression
                pattern_info = self.equivalence_patterns[cluster_type]
                cluster_id = hashlib.md5(str(cluster_functions).encode()).hexdigest()[:6]
                
                compressed_clusters[f"@semantic:{cluster_type}_{cluster_id}"] = {
                    'count': len(cluster_functions),
                    'canonical': pattern_info['canonical'],
                    'compression': f"{len(cluster_functions)}x",
                    'functions': [f['signature'] for f in cluster_functions]
                }
        
        return compressed_clusters
    
    def extract_signature(self, func: str) -> str:
        """
        Extract function signature for comparison
        """
        # Extract function name and parameters
        func_match = re.search(r'def\s+(\w+)\s*\(([^)]*)\)', func)
        if func_match:
            name = func_match.group(1)
            params = func_match.group(2)
            # Normalize parameters
            param_list = [p.strip().split('=')[0].strip() for p in params.split(',') if p.strip()]
            return f"{name}({','.join(param_list)})"
        return ""
    
    def compress_similar_logic(self, code_blocks: List[str]) -> Dict:
        """
        Compress code blocks with similar logic flow
        """
        logic_patterns = {}
        
        for block in code_blocks:
            # Extract control flow pattern
            flow = self.extract_control_flow(block)
            flow_hash = hashlib.md5(flow.encode()).hexdigest()[:6]
            
            if flow_hash not in logic_patterns:
                logic_patterns[flow_hash] = {
                    'pattern': flow,
                    'instances': [],
                    'compression': 1
                }
            
            logic_patterns[flow_hash]['instances'].append(block)
            logic_patterns[flow_hash]['compression'] = len(logic_patterns[flow_hash]['instances'])
        
        # Return compressed representation
        compressed = {}
        for pattern_id, pattern_info in logic_patterns.items():
            if pattern_info['compression'] > 1:
                compressed[f"@logic:{pattern_id}"] = {
                    'pattern': pattern_info['pattern'],
                    'count': pattern_info['compression'],
                    'compression': f"{pattern_info['compression']}x",
                    'sample': pattern_info['instances'][0][:100]
                }
        
        return compressed
    
    def extract_control_flow(self, code: str) -> str:
        """
        Extract control flow pattern from code
        """
        # Simplified control flow extraction
        flow_elements = []
        
        if 'if ' in code:
            flow_elements.append('IF')
        if 'else' in code:
            flow_elements.append('ELSE')
        if 'elif' in code:
            flow_elements.append('ELIF')
        if 'for ' in code:
            flow_elements.append('FOR')
        if 'while ' in code:
            flow_elements.append('WHILE')
        if 'try:' in code:
            flow_elements.append('TRY')
        if 'except' in code:
            flow_elements.append('EXCEPT')
        if 'finally:' in code:
            flow_elements.append('FINALLY')
        if 'return ' in code:
            flow_elements.append('RETURN')
        if 'yield ' in code:
            flow_elements.append('YIELD')
        
        return '-'.join(flow_elements) if flow_elements else 'SEQUENTIAL'
    
    def hash_based_dedup(self, code_segments: List[str]) -> Dict:
        """
        Exact deduplication using hashing
        """
        seen = {}
        duplicates = defaultdict(list)
        
        for i, segment in enumerate(code_segments):
            # Normalize whitespace for comparison
            normalized = re.sub(r'\s+', ' ', segment.strip())
            segment_hash = hashlib.md5(normalized.encode()).hexdigest()[:8]
            
            if segment_hash in seen:
                duplicates[segment_hash].append(i)
            else:
                seen[segment_hash] = {
                    'index': i,
                    'content': segment,
                    'normalized': normalized
                }
        
        # Create compressed representation
        compressed = {}
        for hash_id, indices in duplicates.items():
            if len(indices) > 0:  # Has duplicates
                original = seen[hash_id]['content']
                compressed[f"@exact:{hash_id}"] = {
                    'occurrences': len(indices) + 1,  # +1 for original
                    'indices': [seen[hash_id]['index']] + indices,
                    'compression': f"{len(indices) + 1}x",
                    'sample': original[:100] + '...' if len(original) > 100 else original
                }
        
        return compressed
    
    def variable_name_normalization(self, code: str) -> Tuple[str, Dict]:
        """
        Normalize variable names to find equivalent code
        """
        # Find all variable names
        var_pattern = r'\b([a-z_][a-z0-9_]*)\b'
        variables = re.findall(var_pattern, code)
        
        # Count frequency
        var_counts = defaultdict(int)
        for var in variables:
            if var not in ['def', 'class', 'if', 'else', 'for', 'while', 'try', 'except', 
                          'return', 'import', 'from', 'as', 'in', 'is', 'not', 'and', 'or']:
                var_counts[var] += 1
        
        # Create mapping for frequent variables
        var_mapping = {}
        for i, (var, count) in enumerate(sorted(var_counts.items(), key=lambda x: x[1], reverse=True)):
            if count > 2:  # Variable used more than twice
                var_mapping[var] = f"v{i}"
        
        # Apply normalization
        normalized = code
        for original, normalized_name in var_mapping.items():
            normalized = re.sub(r'\b' + original + r'\b', normalized_name, normalized)
        
        return normalized, var_mapping
    
    def semantic_similarity_score(self, code1: str, code2: str) -> float:
        """
        Calculate semantic similarity between two code segments
        """
        # Normalize both
        norm1, _ = self.variable_name_normalization(code1)
        norm2, _ = self.variable_name_normalization(code2)
        
        # Extract features
        features1 = self.extract_semantic_features(norm1)
        features2 = self.extract_semantic_features(norm2)
        
        # Calculate similarity
        common = sum(1 for f in features1 if f in features2)
        total = len(set(features1 + features2))
        
        return common / total if total > 0 else 0.0
    
    def extract_semantic_features(self, code: str) -> List[str]:
        """
        Extract semantic features from code
        """
        features = []
        
        # Control flow features
        features.append(f"flow:{self.extract_control_flow(code)}")
        
        # Function calls
        func_calls = re.findall(r'(\w+)\s*\(', code)
        features.extend([f"call:{fc}" for fc in func_calls[:5]])
        
        # Operations
        if '+' in code: features.append('op:add')
        if '-' in code: features.append('op:sub')
        if '*' in code: features.append('op:mul')
        if '/' in code: features.append('op:div')
        if '==' in code: features.append('op:eq')
        if '!=' in code: features.append('op:neq')
        
        # Data structures
        if '[' in code and ']' in code: features.append('ds:list')
        if '{' in code and '}' in code: features.append('ds:dict')
        if '(' in code and ')' in code: features.append('ds:tuple')
        
        return features
    
    def apply_semantic_deduplication(self, content: str) -> Tuple[str, Dict]:
        """
        Apply all semantic deduplication techniques
        """
        # Split content into logical segments
        segments = self.split_into_segments(content)
        
        # Find exact duplicates
        exact_dups = self.hash_based_dedup(segments)
        
        # Find equivalent functions
        functions = [s for s in segments if 'def ' in s]
        equivalent_funcs = self.find_equivalent_functions(functions)
        
        # Find similar logic blocks
        logic_blocks = [s for s in segments if any(kw in s for kw in ['if ', 'for ', 'while '])]
        similar_logic = self.compress_similar_logic(logic_blocks)
        
        # Build compressed representation
        compressed_content = content
        total_compression = 1.0
        
        # Replace exact duplicates
        for dup_id, dup_info in exact_dups.items():
            if dup_info['occurrences'] > 2:
                # Replace all but first occurrence
                for idx in dup_info['indices'][1:]:
                    if idx < len(segments):
                        compressed_content = compressed_content.replace(
                            segments[idx], 
                            f"{dup_id}",
                            1
                        )
                total_compression *= dup_info['occurrences']
        
        return compressed_content, {
            'exact_duplicates': exact_dups,
            'equivalent_functions': equivalent_funcs,
            'similar_logic': similar_logic,
            'total_compression': total_compression,
            'segments_analyzed': len(segments)
        }
    
    def split_into_segments(self, content: str) -> List[str]:
        """
        Split content into logical segments for analysis
        """
        segments = []
        
        # Split by function definitions
        func_pattern = r'def\s+\w+[^:]+:.*?(?=\ndef|\nclass|\Z)'
        functions = re.findall(func_pattern, content, re.DOTALL)
        segments.extend(functions)
        
        # Split by class definitions
        class_pattern = r'class\s+\w+[^:]+:.*?(?=\nclass|\ndef|\Z)'
        classes = re.findall(class_pattern, content, re.DOTALL)
        segments.extend(classes)
        
        # Split by logical blocks
        block_pattern = r'(?:if|for|while|try)[^:]+:.*?(?=\n(?:if|for|while|try|def|class)|\Z)'
        blocks = re.findall(block_pattern, content, re.DOTALL)
        segments.extend(blocks)
        
        return segments
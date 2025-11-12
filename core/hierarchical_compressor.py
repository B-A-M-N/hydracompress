import hashlib
import re
from typing import Dict, List, Tuple, Optional, Any
from collections import defaultdict
import numpy as np

class HierarchicalCompressor:
    """Multi-level compression pipeline for maximum compression ratio"""
    
    def __init__(self):
        self.levels = {
            'L1': 'Code-level patterns',
            'L2': 'Block-level compression', 
            'L3': 'Meta-patterns',
            'L4': 'Reference compression'
        }
        self.compression_map = defaultdict(dict)
        self.meta_pattern_dict = {}
        
    def compress_hierarchical(self, content: str) -> Dict:
        """Compress at multiple abstraction levels"""
        
        # Level 1: Function/Class level
        level1, l1_map = self.compress_functions(content)
        self.compression_map['L1'] = l1_map
        
        # Level 2: Block patterns (if/else, try/except)
        level2, l2_map = self.compress_blocks(level1)
        self.compression_map['L2'] = l2_map
        
        # Level 3: Meta-patterns (patterns of patterns)
        level3, l3_map = self.compress_meta_patterns(level2)
        self.compression_map['L3'] = l3_map
        
        # Level 4: Reference substitution
        level4, l4_map = self.compress_references(level3)
        self.compression_map['L4'] = l4_map
        
        return {
            'compressed': level4,
            'compression_map': dict(self.compression_map),
            'ratio': len(content) / len(level4) if level4 else 0,
            'stages': {
                'L1_size': len(level1),
                'L2_size': len(level2),
                'L3_size': len(level3),
                'L4_size': len(level4)
            }
        }
    
    def compress_functions(self, content: str) -> Tuple[str, Dict]:
        """Compress at function/class level"""
        compressed = content
        function_map = {}
        
        # Find all function definitions
        func_pattern = r'def\s+(\w+)\s*\([^)]*\):\s*(?:.*?(?=\ndef\s|\nclass\s|\Z))'
        functions = re.finditer(func_pattern, content, re.DOTALL)
        
        func_signatures = defaultdict(list)
        
        for match in functions:
            func_name = match.group(1)
            func_body = match.group(0)
            
            # Create signature hash
            sig_hash = self._create_function_signature(func_body)
            func_signatures[sig_hash].append((func_name, func_body))
        
        # Replace similar functions with references
        for sig_hash, funcs in func_signatures.items():
            if len(funcs) > 1:  # Multiple similar functions
                # Keep first as template
                template_name, template_body = funcs[0]
                template_id = f"@func_template:{sig_hash[:8]}"
                
                function_map[template_id] = {
                    'template': template_body,
                    'instances': []
                }
                
                # Replace all instances
                for func_name, func_body in funcs:
                    instance_id = f"{template_id}:{func_name}"
                    function_map[template_id]['instances'].append(instance_id)
                    
                    # Extract differences
                    diff = self._extract_diff(template_body, func_body)
                    if diff:
                        compressed = compressed.replace(func_body, f"{instance_id}={diff}")
                    else:
                        compressed = compressed.replace(func_body, instance_id)
        
        return compressed, function_map
    
    def compress_blocks(self, content: str) -> Tuple[str, Dict]:
        """Compress control flow blocks"""
        compressed = content
        block_map = {}
        
        # Common block patterns
        block_patterns = {
            'if_else': r'if\s+(.+?):\s*(.*?)(?:else:\s*(.*?))?(?=\n\S|\Z)',
            'for_loop': r'for\s+(\w+)\s+in\s+(.+?):\s*(.*?)(?=\n\S|\Z)',
            'while_loop': r'while\s+(.+?):\s*(.*?)(?=\n\S|\Z)',
            'try_except': r'try:\s*(.*?)except\s*(.+?):\s*(.*?)(?=\n\S|\Z)',
            'with_block': r'with\s+(.+?)\s+as\s+(\w+):\s*(.*?)(?=\n\S|\Z)',
        }
        
        for block_type, pattern in block_patterns.items():
            matches = list(re.finditer(pattern, content, re.DOTALL | re.MULTILINE))
            
            block_groups = defaultdict(list)
            
            for match in matches:
                block_content = match.group(0)
                block_hash = hashlib.md5(block_content.encode()).hexdigest()[:8]
                block_groups[block_hash].append(block_content)
            
            # Compress repeated blocks
            for block_hash, blocks in block_groups.items():
                if len(blocks) > 2:  # Repeated 3+ times
                    block_id = f"@block:{block_type}:{block_hash}"
                    block_map[block_id] = {
                        'type': block_type,
                        'template': blocks[0],
                        'count': len(blocks)
                    }
                    
                    # Replace all instances
                    for i, block in enumerate(blocks):
                        instance_ref = f"{block_id}[{i}]"
                        compressed = compressed.replace(block, instance_ref, 1)
        
        return compressed, block_map
    
    def compress_meta_patterns(self, content: str) -> Tuple[str, Dict]:
        """Find and compress patterns of patterns"""
        compressed = content
        meta_map = {}
        
        # Find sequences of pattern references
        pattern_sequence = r'(@\w+:[a-f0-9]+(?:\[\d+\])?(?:\s*)?){2,}'
        sequences = re.finditer(pattern_sequence, content)
        
        sequence_counts = defaultdict(int)
        sequence_positions = defaultdict(list)
        
        for match in sequences:
            sequence = match.group(0)
            sequence_counts[sequence] += 1
            sequence_positions[sequence].append(match.span())
        
        # Replace frequent sequences with meta-patterns
        for sequence, count in sequence_counts.items():
            if count > 2:  # Appears 3+ times
                meta_hash = hashlib.md5(sequence.encode()).hexdigest()[:8]
                meta_id = f"@meta:{meta_hash}"
                
                meta_map[meta_id] = {
                    'sequence': sequence,
                    'count': count,
                    'components': re.findall(r'@\w+:[a-f0-9]+(?:\[\d+\])?', sequence)
                }
                
                # Replace in reverse order to maintain positions
                for start, end in reversed(sequence_positions[sequence]):
                    compressed = compressed[:start] + meta_id + compressed[end:]
        
        # Second pass: Find meta-meta patterns
        meta_meta_pattern = r'(@meta:[a-f0-9]+(?:\s*)?){2,}'
        meta_sequences = re.finditer(meta_meta_pattern, compressed)
        
        meta_meta_map = {}
        for match in meta_sequences:
            mm_sequence = match.group(0)
            if compressed.count(mm_sequence) > 2:
                mm_hash = hashlib.md5(mm_sequence.encode()).hexdigest()[:8]
                mm_id = f"@metameta:{mm_hash}"
                
                meta_meta_map[mm_id] = mm_sequence
                compressed = compressed.replace(mm_sequence, mm_id)
        
        meta_map.update(meta_meta_map)
        return compressed, meta_map
    
    def compress_references(self, content: str) -> Tuple[str, Dict]:
        """Final reference compression pass"""
        compressed = content
        ref_map = {}
        
        # Find all pattern references
        ref_pattern = r'@\w+:[a-f0-9]+(?:\[\d+\])?(?::\w+)?'
        references = re.findall(ref_pattern, content)
        
        # Count reference frequency
        ref_counts = defaultdict(int)
        for ref in references:
            ref_counts[ref] += 1
        
        # Create shortened references for frequent patterns
        ref_index = 0
        for ref, count in sorted(ref_counts.items(), key=lambda x: x[1], reverse=True):
            if count > 3:  # Used more than 3 times
                short_ref = f"${ref_index:x}"  # Hexadecimal short reference
                ref_map[short_ref] = ref
                compressed = compressed.replace(ref, short_ref)
                ref_index += 1
        
        # Remove redundant whitespace
        compressed = re.sub(r'\s+', ' ', compressed)
        compressed = re.sub(r'\n\s*\n', '\n', compressed)
        
        return compressed, ref_map
    
    def _create_function_signature(self, func_body: str) -> str:
        """Create a signature hash for function similarity"""
        # Extract structure, ignore variable names
        structure = re.sub(r'\b\w+\b', 'VAR', func_body)
        structure = re.sub(r'["\'].*?["\']', 'STR', structure)
        structure = re.sub(r'\d+', 'NUM', structure)
        structure = re.sub(r'\s+', ' ', structure)
        
        return hashlib.md5(structure.encode()).hexdigest()
    
    def _extract_diff(self, template: str, instance: str) -> Optional[str]:
        """Extract differences between template and instance"""
        if template == instance:
            return None
        
        # Simple diff extraction (can be enhanced)
        diff_parts = []
        template_lines = template.split('\n')
        instance_lines = instance.split('\n')
        
        for i, (t_line, i_line) in enumerate(zip(template_lines, instance_lines)):
            if t_line != i_line:
                diff_parts.append(f"{i}:{i_line}")
        
        if diff_parts:
            return '|'.join(diff_parts[:3])  # Limit diff size
        return None
    
    def decompress(self, compressed: str, compression_map: Dict) -> str:
        """Decompress content using compression map"""
        decompressed = compressed
        
        # Reverse order decompression (L4 -> L3 -> L2 -> L1)
        for level in ['L4', 'L3', 'L2', 'L1']:
            if level not in compression_map:
                continue
            
            level_map = compression_map[level]
            
            # Replace references with original content
            for ref_id, ref_data in level_map.items():
                if isinstance(ref_data, str):
                    decompressed = decompressed.replace(ref_id, ref_data)
                elif isinstance(ref_data, dict):
                    if 'template' in ref_data:
                        decompressed = decompressed.replace(ref_id, ref_data['template'])
                    elif 'sequence' in ref_data:
                        decompressed = decompressed.replace(ref_id, ref_data['sequence'])
        
        return decompressed
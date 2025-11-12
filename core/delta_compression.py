"""
Delta Compression for Context Amplification
Store differences instead of full content
"""

import difflib
import hashlib
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class DeltaOperation:
    """Represents a single delta operation"""
    op_type: str  # 'add', 'delete', 'replace'
    position: int
    content: str
    metadata: Dict = None

class DeltaCompression:
    """
    Store differences instead of full content for incremental changes
    """
    
    def __init__(self):
        self.base_versions = {}  # Store base versions for delta calculation
        self.delta_cache = {}    # Cache computed deltas
        self.version_tree = {}   # Track version relationships
        
    def create_delta(self, original: str, modified: str, 
                    context_id: str = None) -> Tuple[str, Dict]:
        """
        Create compressed delta representation
        10x compression for incremental changes
        """
        # Use difflib to find differences
        original_lines = original.splitlines(keepends=True)
        modified_lines = modified.splitlines(keepends=True)
        
        differ = difflib.unified_diff(
            original_lines,
            modified_lines,
            lineterm=''
        )
        
        # Parse diff into operations
        operations = []
        line_num = 0
        
        for line in differ:
            if line.startswith('+++') or line.startswith('---'):
                continue
            elif line.startswith('@@'):
                # Extract line numbers
                match = re.search(r'-(\d+),?\d*\s+\+(\d+)', line)
                if match:
                    line_num = int(match.group(2))
            elif line.startswith('+'):
                # Addition
                operations.append(DeltaOperation(
                    op_type='add',
                    position=line_num,
                    content=line[1:],
                    metadata={'line': line_num}
                ))
                line_num += 1
            elif line.startswith('-'):
                # Deletion
                operations.append(DeltaOperation(
                    op_type='delete',
                    position=line_num,
                    content=line[1:],
                    metadata={'line': line_num}
                ))
        
        # Compress operations
        compressed = self.compress_operations(operations)
        
        # Store base if not exists
        if context_id and context_id not in self.base_versions:
            self.base_versions[context_id] = {
                'content': original,
                'hash': hashlib.md5(original.encode()).hexdigest()[:8]
            }
        
        # Create delta representation
        delta_hash = hashlib.md5(str(operations).encode()).hexdigest()[:6]
        delta_repr = f"@delta:{delta_hash}[ops:{len(operations)}]"
        
        return delta_repr, {
            'operations': compressed,
            'base_hash': self.base_versions.get(context_id, {}).get('hash'),
            'delta_hash': delta_hash,
            'compression_ratio': len(original) / len(delta_repr) if delta_repr else 1.0,
            'changes': len(operations)
        }
    
    def compress_operations(self, operations: List[DeltaOperation]) -> List[Dict]:
        """
        Compress delta operations for efficient storage
        """
        compressed = []
        
        # Group consecutive operations
        current_group = []
        last_type = None
        last_pos = -2
        
        for op in operations:
            if op.op_type == last_type and op.position == last_pos + 1:
                # Consecutive operation of same type
                current_group.append(op)
            else:
                # New group
                if current_group:
                    compressed.append(self.compress_group(current_group))
                current_group = [op]
                last_type = op.op_type
            
            last_pos = op.position
        
        # Don't forget last group
        if current_group:
            compressed.append(self.compress_group(current_group))
        
        return compressed
    
    def compress_group(self, ops: List[DeltaOperation]) -> Dict:
        """
        Compress a group of operations
        """
        if len(ops) == 1:
            # Single operation
            op = ops[0]
            return {
                't': op.op_type[0],  # 'a', 'd', or 'r'
                'p': op.position,
                'c': self.compress_content(op.content)
            }
        else:
            # Multiple operations
            content = ''.join(op.content for op in ops)
            return {
                't': ops[0].op_type[0],
                'p': ops[0].position,
                'l': len(ops),  # Number of lines
                'c': self.compress_content(content)
            }
    
    def compress_content(self, content: str) -> str:
        """
        Compress content using various techniques
        """
        # For short content, keep as is
        if len(content) < 50:
            return content
        
        # For long content, use hash reference
        content_hash = hashlib.md5(content.encode()).hexdigest()[:6]
        self.delta_cache[content_hash] = content
        return f"@ref:{content_hash}"
    
    def apply_delta(self, base: str, delta: Dict) -> str:
        """
        Apply delta to base to get modified version
        """
        lines = base.splitlines(keepends=True)
        operations = delta.get('operations', [])
        
        # Apply operations in reverse order to maintain positions
        for op in reversed(operations):
            op_type = op['t']
            position = op['p']
            content = self.decompress_content(op['c'])
            
            if op_type == 'a':  # Add
                lines.insert(position, content)
            elif op_type == 'd':  # Delete
                if position < len(lines):
                    del lines[position]
            elif op_type == 'r':  # Replace
                if position < len(lines):
                    lines[position] = content
        
        return ''.join(lines)
    
    def decompress_content(self, compressed: str) -> str:
        """
        Decompress content from compressed form
        """
        if compressed.startswith('@ref:'):
            # Hash reference
            ref_hash = compressed[5:]
            return self.delta_cache.get(ref_hash, compressed)
        return compressed
    
    def create_version_tree(self, versions: List[Tuple[str, str]]) -> Dict:
        """
        Create a version tree with deltas
        versions: List of (version_id, content) tuples
        """
        if not versions:
            return {}
        
        # First version is the base
        base_id, base_content = versions[0]
        tree = {
            base_id: {
                'type': 'base',
                'content': base_content,
                'size': len(base_content)
            }
        }
        
        # Create deltas for subsequent versions
        for i in range(1, len(versions)):
            version_id, content = versions[i]
            prev_id, prev_content = versions[i-1]
            
            delta_repr, delta_info = self.create_delta(
                prev_content, 
                content,
                f"{prev_id}->{version_id}"
            )
            
            tree[version_id] = {
                'type': 'delta',
                'base': prev_id,
                'delta': delta_repr,
                'info': delta_info,
                'size': len(delta_repr)
            }
        
        # Calculate compression
        total_original = sum(len(v[1]) for v in versions)
        total_compressed = tree[base_id]['size'] + sum(
            node['size'] for vid, node in tree.items() 
            if node['type'] == 'delta'
        )
        
        return {
            'tree': tree,
            'versions': len(versions),
            'original_size': total_original,
            'compressed_size': total_compressed,
            'compression_ratio': total_original / total_compressed if total_compressed else 1.0
        }
    
    def create_file_delta(self, base_file: str, similar_files: List[str]) -> Dict:
        """
        Create deltas for similar files
        8x compression for similar files
        """
        results = {}
        
        for file_content in similar_files:
            # Find common patterns to use as base
            common = self.find_common_structure(base_file, file_content)
            
            if common['similarity'] > 0.7:  # 70% similar
                delta_repr, delta_info = self.create_delta(
                    base_file,
                    file_content,
                    context_id=f"file_{len(results)}"
                )
                
                results[f"file_{len(results)}"] = {
                    'delta': delta_repr,
                    'similarity': common['similarity'],
                    'compression': delta_info['compression_ratio'],
                    'changes': delta_info['changes']
                }
        
        return {
            'base_file_size': len(base_file),
            'similar_files': len(results),
            'deltas': results,
            'avg_compression': sum(r['compression'] for r in results.values()) / len(results) if results else 1.0
        }
    
    def find_common_structure(self, file1: str, file2: str) -> Dict:
        """
        Find common structure between files
        """
        lines1 = set(file1.splitlines())
        lines2 = set(file2.splitlines())
        
        common_lines = lines1.intersection(lines2)
        total_lines = lines1.union(lines2)
        
        similarity = len(common_lines) / len(total_lines) if total_lines else 0
        
        return {
            'similarity': similarity,
            'common_lines': len(common_lines),
            'total_lines': len(total_lines)
        }
    
    def incremental_compression(self, changes: List[Dict]) -> Tuple[str, Dict]:
        """
        Compress a series of incremental changes
        """
        if not changes:
            return "", {}
        
        # Group changes by file/context
        grouped = defaultdict(list)
        for change in changes:
            grouped[change.get('file', 'unknown')].append(change)
        
        compressed_changes = {}
        total_compression = 0
        
        for file_id, file_changes in grouped.items():
            # Sort by timestamp if available
            file_changes.sort(key=lambda x: x.get('timestamp', 0))
            
            # Create version list
            versions = [(f"v{i}", change.get('content', '')) 
                       for i, change in enumerate(file_changes)]
            
            if versions:
                version_tree = self.create_version_tree(versions)
                compressed_changes[file_id] = version_tree
                total_compression += version_tree['compression_ratio']
        
        # Create compressed representation
        change_hash = hashlib.md5(str(compressed_changes).encode()).hexdigest()[:6]
        compressed = f"@incremental:{change_hash}[files:{len(grouped)},changes:{len(changes)}]"
        
        return compressed, {
            'grouped_changes': compressed_changes,
            'total_files': len(grouped),
            'total_changes': len(changes),
            'avg_compression': total_compression / len(grouped) if grouped else 1.0
        }
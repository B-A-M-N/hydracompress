import re
"""
Hierarchical Context Trees for Context Amplification
Build compressed context hierarchy for efficient retrieval
"""

import hashlib
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

class HierarchyLevel(Enum):
    """Levels of detail in the hierarchy"""
    PROJECT = 0      # Highest level - entire project
    MODULE = 1       # Module/package level
    CLASS = 2        # Class level
    METHOD = 3       # Method/function level
    IMPLEMENTATION = 4  # Full implementation details

@dataclass
class ContextNode:
    """Node in the hierarchical context tree"""
    level: HierarchyLevel
    name: str
    compressed: str
    children: List['ContextNode']
    metadata: Dict
    size: int
    compression_ratio: float

class HierarchicalContextTree:
    """
    Build compressed context hierarchy for maximum information density
    """
    
    def __init__(self):
        self.root = None
        self.node_index = {}  # Fast lookup by path
        self.compression_stats = {
            HierarchyLevel.PROJECT: 1000,      # 1000x compression
            HierarchyLevel.MODULE: 100,        # 100x compression
            HierarchyLevel.CLASS: 20,          # 20x compression
            HierarchyLevel.METHOD: 5,          # 5x compression
            HierarchyLevel.IMPLEMENTATION: 1   # No compression (full detail)
        }
    
    def build_hierarchy(self, codebase: Dict[str, str]) -> ContextNode:
        """
        Create hierarchical representation of codebase
        """
        # Build project root
        project_name = self.extract_project_name(codebase)
        self.root = ContextNode(
            level=HierarchyLevel.PROJECT,
            name=project_name,
            compressed=f"@project:{project_name}",
            children=[],
            metadata={'files': len(codebase)},
            size=sum(len(content) for content in codebase.values()),
            compression_ratio=self.compression_stats[HierarchyLevel.PROJECT]
        )
        
        # Build module level
        modules = self.extract_modules(codebase)
        for module_name, module_files in modules.items():
            module_node = self.build_module_node(module_name, module_files)
            self.root.children.append(module_node)
            self.node_index[f"/{module_name}"] = module_node
        
        return self.root
    
    def extract_project_name(self, codebase: Dict) -> str:
        """Extract project name from codebase"""
        # Simple heuristic - could be more sophisticated
        if 'setup.py' in codebase:
            # Try to extract from setup.py
            import re
            match = re.search(r'name\s*=\s*["\']([^"\']+)["\']', codebase['setup.py'])
            if match:
                return match.group(1)
        
        # Fallback to common directory name
        paths = list(codebase.keys())
        if paths:
            common_prefix = paths[0].split('/')[0] if '/' in paths[0] else 'project'
            return common_prefix
        
        return 'project'
    
    def extract_modules(self, codebase: Dict) -> Dict[str, List]:
        """Group files into modules"""
        modules = {}
        
        for filepath, content in codebase.items():
            # Extract module from path
            parts = filepath.split('/')
            if len(parts) > 1:
                module = parts[0]
            else:
                module = 'root'
            
            if module not in modules:
                modules[module] = []
            
            modules[module].append({
                'path': filepath,
                'content': content
            })
        
        return modules
    
    def build_module_node(self, module_name: str, files: List[Dict]) -> ContextNode:
        """Build a module-level node"""
        module_content = '\n'.join(f['content'] for f in files)
        
        # Extract classes and functions
        classes = self.extract_classes(module_content)
        functions = self.extract_functions(module_content)
        
        # Create compressed representation
        class_names = ','.join([c['name'] for c in classes[:5]])
        func_names = ','.join([f['name'] for f in functions[:5]])
        
        compressed = f"@module:{module_name}[classes:{class_names}][funcs:{func_names}]"
        
        # Create node
        node = ContextNode(
            level=HierarchyLevel.MODULE,
            name=module_name,
            compressed=compressed,
            children=[],
            metadata={
                'files': len(files),
                'classes': len(classes),
                'functions': len(functions)
            },
            size=len(module_content),
            compression_ratio=self.compression_stats[HierarchyLevel.MODULE]
        )
        
        # Add class nodes
        for class_info in classes:
            class_node = self.build_class_node(class_info)
            node.children.append(class_node)
            self.node_index[f"/{module_name}/{class_info['name']}"] = class_node
        
        return node
    
    def extract_classes(self, content: str) -> List[Dict]:
        """Extract class definitions"""
        import re
        classes = []
        
        pattern = r'class\s+(\w+)(?:\([^)]*\))?:\s*\n((?:\s{4,}.*\n)*)'
        matches = re.finditer(pattern, content)
        
        for match in matches:
            class_name = match.group(1)
            class_body = match.group(2) if match.group(2) else ""
            
            # Extract methods from class
            methods = re.findall(r'def\s+(\w+)\s*\(', class_body)
            
            classes.append({
                'name': class_name,
                'body': class_body,
                'methods': methods
            })
        
        return classes
    
    def extract_functions(self, content: str) -> List[Dict]:
        """Extract top-level functions"""
        import re
        functions = []
        
        # Find functions not inside classes
        lines = content.split('\n')
        in_class = False
        
        for i, line in enumerate(lines):
            if line.startswith('class '):
                in_class = True
            elif not line.startswith(' ') and not line.startswith('\t'):
                in_class = False
            
            if not in_class and line.startswith('def '):
                match = re.match(r'def\s+(\w+)\s*\(([^)]*)\)', line)
                if match:
                    functions.append({
                        'name': match.group(1),
                        'params': match.group(2),
                        'line': i
                    })
        
        return functions
    
    def build_class_node(self, class_info: Dict) -> ContextNode:
        """Build a class-level node"""
        methods = class_info.get('methods', [])
        
        # Create compressed representation
        method_list = ','.join(methods[:8])
        if len(methods) > 8:
            method_list += f'+{len(methods)-8}'
        
        compressed = f"@class:{class_info['name']}[{method_list}]"
        
        node = ContextNode(
            level=HierarchyLevel.CLASS,
            name=class_info['name'],
            compressed=compressed,
            children=[],
            metadata={'methods': len(methods)},
            size=len(class_info.get('body', '')),
            compression_ratio=self.compression_stats[HierarchyLevel.CLASS]
        )
        
        # Add method nodes
        for method_name in methods:
            method_node = self.build_method_node(method_name, class_info['name'])
            node.children.append(method_node)
        
        return node
    
    def build_method_node(self, method_name: str, class_name: str) -> ContextNode:
        """Build a method-level node"""
        compressed = f"@method:{class_name}.{method_name}()"
        
        return ContextNode(
            level=HierarchyLevel.METHOD,
            name=method_name,
            compressed=compressed,
            children=[],
            metadata={'class': class_name},
            size=100,  # Placeholder
            compression_ratio=self.compression_stats[HierarchyLevel.METHOD]
        )
    
    def compress_with_hierarchy(self, query: str, codebase: Dict) -> Tuple[str, Dict]:
        """
        Include different levels based on query relevance
        """
        if not self.root:
            self.root = self.build_hierarchy(codebase)
        
        # Calculate relevance scores
        relevance = self.calculate_relevance(query, self.root)
        
        # Select levels to include
        if relevance['score'] > 0.8:
            # High relevance - include deep levels
            levels = [HierarchyLevel.CLASS, HierarchyLevel.METHOD, HierarchyLevel.IMPLEMENTATION]
        elif relevance['score'] > 0.5:
            # Medium relevance - include mid levels
            levels = [HierarchyLevel.MODULE, HierarchyLevel.CLASS]
        else:
            # Low relevance - only high-level context
            levels = [HierarchyLevel.PROJECT, HierarchyLevel.MODULE]
        
        # Build compressed context
        compressed = self.build_compressed_context(self.root, levels, relevance['relevant_nodes'])
        
        return compressed, {
            'relevance_score': relevance['score'],
            'levels_included': [l.name for l in levels],
            'nodes_included': len(relevance['relevant_nodes']),
            'compression_ratio': self.calculate_total_compression(levels)
        }
    
    def calculate_relevance(self, query: str, node: ContextNode) -> Dict:
        """Calculate relevance of nodes to query"""
        query_terms = query.lower().split()
        relevant_nodes = []
        
        def score_node(n: ContextNode, depth: int = 0) -> float:
            # Check if node name matches query terms
            name_score = sum(1 for term in query_terms if term in n.name.lower())
            
            # Check metadata
            metadata_score = 0
            for key, value in n.metadata.items():
                if any(term in str(value).lower() for term in query_terms):
                    metadata_score += 1
            
            # Depth penalty (prefer higher-level matches)
            depth_penalty = 0.9 ** depth
            
            score = (name_score + metadata_score * 0.5) * depth_penalty
            
            if score > 0:
                relevant_nodes.append(n)
            
            # Recursively score children
            for child in n.children:
                score += score_node(child, depth + 1) * 0.5
            
            return score
        
        total_score = score_node(node)
        max_score = len(query_terms) * 2  # Maximum possible score
        
        return {
            'score': min(total_score / max_score, 1.0) if max_score > 0 else 0.0,
            'relevant_nodes': relevant_nodes
        }
    
    def build_compressed_context(self, node: ContextNode, levels: List[HierarchyLevel], 
                                relevant_nodes: List[ContextNode]) -> str:
        """Build compressed context from selected levels"""
        context_parts = []
        
        def traverse(n: ContextNode, include_children: bool = True):
            # Include node if it's at the right level or is relevant
            if n.level in levels or n in relevant_nodes:
                context_parts.append(n.compressed)
                
                # Add metadata if important
                if n.metadata.get('classes', 0) > 10:
                    context_parts.append(f"  # {n.metadata['classes']} classes")
                if n.metadata.get('methods', 0) > 20:
                    context_parts.append(f"  # {n.metadata['methods']} methods")
            
            # Traverse children if needed
            if include_children and n.level.value < max(l.value for l in levels):
                for child in n.children:
                    traverse(child)
        
        traverse(node)
        
        return '\n'.join(context_parts)
    
    def calculate_total_compression(self, levels: List[HierarchyLevel]) -> float:
        """Calculate total compression ratio for selected levels"""
        ratios = [self.compression_stats[level] for level in levels]
        # Use geometric mean for combined compression
        if ratios:
            product = 1
            for ratio in ratios:
                product *= ratio
            return product ** (1/len(ratios))
        return 1.0
    
    def get_node_by_path(self, path: str) -> Optional[ContextNode]:
        """Get node by its path in the tree"""
        return self.node_index.get(path)
    
    def expand_node(self, node: ContextNode) -> str:
        """Expand a compressed node to show more detail"""
        if node.level == HierarchyLevel.IMPLEMENTATION:
            # Already at full detail
            return node.metadata.get('full_content', node.compressed)
        
        # Expand to next level
        expanded_parts = [node.compressed]
        for child in node.children:
            expanded_parts.append(f"  {child.compressed}")
        
        return '\n'.join(expanded_parts)
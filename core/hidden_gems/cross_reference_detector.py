"""
Cross-Reference Detection System
Hidden Gem: Detects and tracks cross-references between code elements
"""

import re
import ast
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict
import logging

class CrossReferenceDetector:
    """
    Detects cross-references between functions, classes, and variables
    Critical for understanding code dependencies and compression opportunities
    """
    
    def __init__(self):
        self.logger = logging.getLogger('CrossReferenceDetector')
        
        # Track different types of references
        self.references = {
            'function_calls': defaultdict(set),      # func -> {callers}
            'class_usage': defaultdict(set),         # class -> {users}
            'variable_usage': defaultdict(set),      # var -> {users}
            'import_usage': defaultdict(set),        # import -> {users}
            'inheritance': defaultdict(set),         # class -> {children}
            'composition': defaultdict(set),         # class -> {contained}
        }
        
        # Track definition locations
        self.definitions = {
            'functions': {},  # name -> (file, line)
            'classes': {},    # name -> (file, line)
            'variables': {},  # name -> (file, line)
        }
        
        # Cross-file references
        self.cross_file_refs = defaultdict(lambda: defaultdict(set))
        
    def analyze_code(self, code: str, filename: str = "unknown") -> Dict:
        """
        Analyze code for cross-references
        
        Returns detailed reference map
        """
        
        try:
            tree = ast.parse(code)
            self._analyze_ast(tree, filename)
        except SyntaxError:
            # Fall back to regex-based analysis
            self._analyze_with_regex(code, filename)
        
        return self._build_reference_report()
    
    def _analyze_ast(self, tree: ast.AST, filename: str):
        """Analyze AST for references"""
        
        # First pass: collect definitions
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                self.definitions['functions'][node.name] = (filename, node.lineno)
                
                # Analyze function body for calls
                self._analyze_function_body(node, filename)
                
            elif isinstance(node, ast.ClassDef):
                self.definitions['classes'][node.name] = (filename, node.lineno)
                
                # Track inheritance
                for base in node.bases:
                    if isinstance(base, ast.Name):
                        self.references['inheritance'][base.id].add(node.name)
                
                # Analyze class body
                self._analyze_class_body(node, filename)
                
            elif isinstance(node, ast.Assign):
                # Track variable definitions
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        self.definitions['variables'][target.id] = (filename, node.lineno)
    
    def _analyze_function_body(self, func_node: ast.FunctionDef, filename: str):
        """Analyze function body for references"""
        
        func_name = func_node.name
        
        for node in ast.walk(func_node):
            # Function calls
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    called = node.func.id
                    self.references['function_calls'][called].add(func_name)
                    
                    # Track cross-file if not local
                    if called not in self.definitions['functions']:
                        self.cross_file_refs[filename][called].add(func_name)
                
                elif isinstance(node.func, ast.Attribute):
                    # Method calls
                    if isinstance(node.func.value, ast.Name):
                        obj_name = node.func.value.id
                        method_name = node.func.attr
                        self.references['variable_usage'][obj_name].add(func_name)
            
            # Variable usage
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                self.references['variable_usage'][node.id].add(func_name)
            
            # Class instantiation
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id in self.definitions['classes']:
                    self.references['class_usage'][node.func.id].add(func_name)
    
    def _analyze_class_body(self, class_node: ast.ClassDef, filename: str):
        """Analyze class body for references"""
        
        class_name = class_node.name
        
        for node in ast.walk(class_node):
            if isinstance(node, ast.FunctionDef):
                # Methods within class
                method_name = f"{class_name}.{node.name}"
                
                # Analyze method body
                for inner in ast.walk(node):
                    if isinstance(inner, ast.Call):
                        if isinstance(inner.func, ast.Attribute):
                            if isinstance(inner.func.value, ast.Name):
                                if inner.func.value.id == 'self':
                                    # Self method call
                                    called_method = inner.func.attr
                                    self.references['function_calls'][f"{class_name}.{called_method}"].add(method_name)
                                else:
                                    # External call
                                    self.references['variable_usage'][inner.func.value.id].add(method_name)
    
    def _analyze_with_regex(self, code: str, filename: str):
        """Fallback regex-based analysis"""
        
        # Function definitions
        func_defs = re.findall(r'def\s+(\w+)\s*\(', code)
        for func in func_defs:
            self.definitions['functions'][func] = (filename, 0)
        
        # Class definitions
        class_defs = re.findall(r'class\s+(\w+)[\s\(:]', code)
        for cls in class_defs:
            self.definitions['classes'][cls] = (filename, 0)
        
        # Function calls
        func_calls = re.findall(r'(\w+)\s*\(', code)
        for call in func_calls:
            if call not in ['def', 'class', 'if', 'for', 'while', 'with']:
                self.references['function_calls'][call].add(filename)
        
        # Variable assignments
        assignments = re.findall(r'(\w+)\s*=', code)
        for var in assignments:
            self.definitions['variables'][var] = (filename, 0)
    
    def detect_circular_references(self) -> List[List[str]]:
        """
        Detect circular reference chains
        Hidden gem: Identifies circular dependencies
        """
        
        circular = []
        
        # Build call graph
        graph = defaultdict(set)
        for func, callers in self.references['function_calls'].items():
            for caller in callers:
                graph[caller].add(func)
        
        # Find cycles using DFS
        visited = set()
        rec_stack = []
        
        def find_cycle(node: str, path: List[str]) -> Optional[List[str]]:
            if node in path:
                # Found cycle
                idx = path.index(node)
                return path[idx:]
            
            if node in visited:
                return None
            
            visited.add(node)
            path.append(node)
            
            for neighbor in graph[node]:
                cycle = find_cycle(neighbor, path[:])
                if cycle:
                    circular.append(cycle)
            
            return None
        
        for node in list(graph.keys()):  # Create a list copy to avoid RuntimeError
            if node not in visited:
                find_cycle(node, [])
        
        return circular
    
    def find_unused_definitions(self) -> Dict[str, List[str]]:
        """
        Find unused functions, classes, and variables
        Hidden gem: Dead code detection
        """
        
        unused = {
            'functions': [],
            'classes': [],
            'variables': []
        }
        
        # Check functions
        for func in self.definitions['functions']:
            if func not in self.references['function_calls'] or \
               len(self.references['function_calls'][func]) == 0:
                # Skip special methods
                if not func.startswith('__') and func != 'main':
                    unused['functions'].append(func)
        
        # Check classes
        for cls in self.definitions['classes']:
            if cls not in self.references['class_usage'] or \
               len(self.references['class_usage'][cls]) == 0:
                unused['classes'].append(cls)
        
        # Check variables
        for var in self.definitions['variables']:
            if var not in self.references['variable_usage'] or \
               len(self.references['variable_usage'][var]) == 0:
                # Skip common names
                if var not in ['_', '__', 'self', 'cls']:
                    unused['variables'].append(var)
        
        return unused
    
    def calculate_coupling_score(self) -> float:
        """
        Calculate coupling score (0-1, lower is better)
        Hidden gem: Measures code interdependency
        """
        
        if not self.definitions['functions'] and not self.definitions['classes']:
            return 0.0
        
        total_elements = len(self.definitions['functions']) + len(self.definitions['classes'])
        total_references = 0
        
        for refs in self.references['function_calls'].values():
            total_references += len(refs)
        
        for refs in self.references['class_usage'].values():
            total_references += len(refs)
        
        # Normalize by total elements
        max_possible = total_elements * (total_elements - 1)
        if max_possible == 0:
            return 0.0
        
        return min(1.0, total_references / max_possible)
    
    def find_reference_clusters(self) -> List[Set[str]]:
        """
        Find clusters of highly interconnected code
        Hidden gem: Identifies tightly coupled components
        """
        
        clusters = []
        processed = set()
        
        # Build bidirectional graph
        graph = defaultdict(set)
        
        for func, callers in self.references['function_calls'].items():
            for caller in callers:
                graph[func].add(caller)
                graph[caller].add(func)
        
        # Find connected components
        def find_component(node: str, component: Set[str]):
            if node in processed:
                return
            
            processed.add(node)
            component.add(node)
            
            for neighbor in graph[node]:
                find_component(neighbor, component)
        
        for node in graph:
            if node not in processed:
                component = set()
                find_component(node, component)
                if len(component) > 1:
                    clusters.append(component)
        
        return clusters
    
    def get_reference_depth(self, start: str) -> Dict[str, int]:
        """
        Calculate reference depth from a starting point
        Hidden gem: Measures call chain depth
        """
        
        depth_map = {start: 0}
        queue = [(start, 0)]
        visited = set()
        
        while queue:
            current, depth = queue.pop(0)
            
            if current in visited:
                continue
            
            visited.add(current)
            
            # Get all references from current
            if current in self.references['function_calls']:
                for called in self.references['function_calls'][current]:
                    if called not in depth_map:
                        depth_map[called] = depth + 1
                        queue.append((called, depth + 1))
        
        return depth_map
    
    def _build_reference_report(self) -> Dict:
        """Build comprehensive reference report"""
        
        return {
            'total_functions': len(self.definitions['functions']),
            'total_classes': len(self.definitions['classes']),
            'total_variables': len(self.definitions['variables']),
            'function_calls': dict(self.references['function_calls']),
            'class_usage': dict(self.references['class_usage']),
            'variable_usage': dict(self.references['variable_usage']),
            'inheritance': dict(self.references['inheritance']),
            'cross_file_refs': dict(self.cross_file_refs),
            'circular_refs': self.detect_circular_references(),
            'unused': self.find_unused_definitions(),
            'coupling_score': self.calculate_coupling_score(),
            'clusters': [list(c) for c in self.find_reference_clusters()],
        }
    
    def optimize_for_compression(self, code: str) -> Tuple[str, Dict]:
        """
        Optimize code based on reference analysis
        Hidden gem: Reorders code for better compression
        """
        
        analysis = self.analyze_code(code)
        
        # Find optimal ordering based on references
        # Group related functions together
        clusters = analysis['clusters']
        
        # Parse code into sections
        sections = self._parse_code_sections(code)
        
        # Reorder sections based on clusters
        optimized = []
        used_sections = set()
        
        # First, add clustered sections
        for cluster in clusters:
            for element in cluster:
                if element in sections and element not in used_sections:
                    optimized.append(sections[element])
                    used_sections.add(element)
        
        # Add remaining sections
        for name, section in sections.items():
            if name not in used_sections:
                optimized.append(section)
        
        optimized_code = '\n\n'.join(optimized)
        
        return optimized_code, {
            'reordered_elements': len(used_sections),
            'clusters_found': len(clusters),
            'optimization_ratio': len(optimized_code) / len(code)
        }
    
    def _parse_code_sections(self, code: str) -> Dict[str, str]:
        """Parse code into named sections"""
        
        sections = {}
        lines = code.split('\n')
        
        current_section = []
        current_name = None
        
        for line in lines:
            # Check for new section
            if line.strip().startswith('def '):
                # Save previous section
                if current_name and current_section:
                    sections[current_name] = '\n'.join(current_section)
                
                # Start new section
                match = re.match(r'def\s+(\w+)', line)
                if match:
                    current_name = match.group(1)
                    current_section = [line]
            
            elif line.strip().startswith('class '):
                # Save previous section
                if current_name and current_section:
                    sections[current_name] = '\n'.join(current_section)
                
                # Start new section
                match = re.match(r'class\s+(\w+)', line)
                if match:
                    current_name = match.group(1)
                    current_section = [line]
            
            elif current_section:
                current_section.append(line)
        
        # Save last section
        if current_name and current_section:
            sections[current_name] = '\n'.join(current_section)
        
        return sections
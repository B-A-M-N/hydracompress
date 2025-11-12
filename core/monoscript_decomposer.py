#!/usr/bin/env python3
"""
Monoscript Decomposer
Breaks down monoscripts into their original independent modules
The inverse of monoscript generation - for validation and reconstruction
"""

import ast
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict


@dataclass
class ModuleInfo:
    """Information about a decomposed module"""
    name: str
    imports: List[str]
    classes: List[str]
    functions: List[str]
    content: str
    dependencies: List[str]


class MonoscriptDecomposer:
    """
    Decomposes monoscripts back into individual modules
    Reconstructs the original file structure from compressed code
    """
    
    def __init__(self, debug: bool = False):
        """
        Initialize the decomposer
        
        Args:
            debug: Enable debug output
        """
        self.debug = debug
        self.modules = {}
        self.shared_patterns = {}
        self.import_map = defaultdict(set)
    
    def decompose(self, monoscript: str) -> Dict[str, ModuleInfo]:
        """
        Decompose a monoscript into individual modules
        
        Args:
            monoscript: The monoscript to decompose
            
        Returns:
            Dictionary mapping module names to ModuleInfo objects
        """
        if self.debug:
            print("🔍 Decomposing monoscript...")
        
        # Parse the monoscript
        tree = self._parse_monoscript(monoscript)
        
        # Extract components
        imports = self._extract_imports(tree)
        classes = self._extract_classes(tree)
        functions = self._extract_functions(tree)
        
        # Identify module boundaries
        modules = self._identify_modules(classes, functions)
        
        # Reconstruct individual files
        reconstructed = self._reconstruct_modules(modules, imports, monoscript)
        
        if self.debug:
            print(f"   Decomposed into {len(reconstructed)} modules")
            for name in reconstructed:
                print(f"     - {name}")
        
        return reconstructed
    
    def _parse_monoscript(self, monoscript: str) -> Optional[ast.Module]:
        """Parse monoscript into AST"""
        try:
            return ast.parse(monoscript)
        except SyntaxError as e:
            if self.debug:
                print(f"   ⚠️ Syntax error in monoscript: {e}")
            # Try to fix common issues
            fixed = self._fix_syntax_issues(monoscript)
            try:
                return ast.parse(fixed)
            except:
                return None
    
    def _fix_syntax_issues(self, code: str) -> str:
        """Fix common syntax issues in monoscript"""
        lines = code.split('\n')
        fixed_lines = []
        
        for line in lines:
            # Fix incomplete class/function definitions
            if line.strip().endswith(':') and not line.strip().startswith('#'):
                fixed_lines.append(line)
                # Check if next line has proper indentation
                if len(fixed_lines) < len(lines) - 1:
                    next_line = lines[lines.index(line) + 1]
                    if not next_line.strip() or not next_line.startswith(' '):
                        fixed_lines.append('    pass')
            else:
                fixed_lines.append(line)
        
        return '\n'.join(fixed_lines)
    
    def _extract_imports(self, tree: ast.Module) -> Dict[str, List[str]]:
        """Extract and categorize imports"""
        imports = {
            'standard': [],
            'third_party': [],
            'local': []
        }
        
        if not tree:
            return imports
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    import_str = f"import {alias.name}"
                    if alias.asname:
                        import_str += f" as {alias.asname}"
                    
                    # Categorize import
                    if self._is_standard_library(alias.name):
                        imports['standard'].append(import_str)
                    else:
                        imports['third_party'].append(import_str)
            
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for alias in node.names:
                    import_str = f"from {module} import {alias.name}"
                    if alias.asname:
                        import_str += f" as {alias.asname}"
                    
                    if self._is_standard_library(module):
                        imports['standard'].append(import_str)
                    elif module.startswith('.'):
                        imports['local'].append(import_str)
                    else:
                        imports['third_party'].append(import_str)
        
        return imports
    
    def _is_standard_library(self, module: str) -> bool:
        """Check if module is part of Python standard library"""
        standard_modules = {
            'os', 'sys', 'json', 're', 'math', 'random', 'datetime',
            'collections', 'itertools', 'functools', 'typing', 'pathlib',
            'asyncio', 'threading', 'multiprocessing', 'subprocess',
            'pickle', 'csv', 'sqlite3', 'urllib', 'http', 'socket'
        }
        
        # Check if it's a standard module or submodule
        base_module = module.split('.')[0] if module else ''
        return base_module in standard_modules
    
    def _extract_classes(self, tree: ast.Module) -> List[Dict]:
        """Extract class definitions"""
        classes = []
        
        if not tree:
            return classes
        
        # Look for classes in the tree body first (top-level)
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                class_info = {
                    'name': node.name,
                    'methods': [],
                    'attributes': [],
                    'bases': [self._get_name(base) for base in node.bases],
                    'decorators': [self._get_name(dec) for dec in node.decorator_list],
                    'docstring': ast.get_docstring(node),
                    'source': ast.unparse(node) if hasattr(ast, 'unparse') else ''
                }
                
                # Extract methods
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        class_info['methods'].append(item.name)
                    elif isinstance(item, ast.Assign):
                        for target in item.targets:
                            if isinstance(target, ast.Name):
                                class_info['attributes'].append(target.id)
                
                classes.append(class_info)
        
        return classes
    
    def _extract_functions(self, tree: ast.Module) -> List[Dict]:
        """Extract standalone function definitions"""
        functions = []
        
        if not tree:
            return functions
        
        # Only get top-level functions (not methods)
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                func_info = {
                    'name': node.name,
                    'args': [arg.arg for arg in node.args.args],
                    'decorators': [self._get_name(dec) for dec in node.decorator_list],
                    'docstring': ast.get_docstring(node),
                    'returns': self._get_name(node.returns) if node.returns else None,
                    'source': ast.unparse(node) if hasattr(ast, 'unparse') else ''
                }
                functions.append(func_info)
        
        return functions
    
    def _get_name(self, node) -> str:
        """Get name from AST node"""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        elif isinstance(node, str):
            return node
        else:
            return str(node)
    
    def _identify_modules(self, classes: List[Dict], functions: List[Dict]) -> Dict[str, Dict]:
        """Identify module boundaries based on naming patterns"""
        modules = defaultdict(lambda: {'classes': [], 'functions': []})
        
        # Group classes by naming patterns
        for class_info in classes:
            class_name = class_info['name']
            
            # Try to identify module from class name
            if 'Model' in class_name or 'Schema' in class_name:
                module = 'models'
            elif 'View' in class_name or 'UI' in class_name:
                module = 'views'
            elif 'Test' in class_name:
                module = 'tests'
            elif 'Config' in class_name or 'Settings' in class_name:
                module = 'config'
            elif 'Utils' in class_name or 'Helper' in class_name:
                module = 'utils'
            elif class_name.startswith('_'):
                module = 'internal'
            else:
                # Use first word of class name as module hint
                words = re.findall(r'[A-Z][a-z]+', class_name)
                module = words[0].lower() if words else 'main'
            
            modules[module]['classes'].append(class_info)
        
        # Group functions by patterns
        for func_info in functions:
            func_name = func_info['name']
            
            # Identify module from function name
            if func_name.startswith('test_'):
                module = 'tests'
            elif func_name.startswith('get_') or func_name.startswith('set_'):
                module = 'utils'
            elif func_name.startswith('validate_'):
                module = 'validators'
            elif func_name.startswith('handle_'):
                module = 'handlers'
            elif func_name.startswith('_'):
                module = 'internal'
            elif any(keyword in func_name for keyword in ['load', 'save', 'read', 'write']):
                module = 'io'
            else:
                module = 'main'
            
            modules[module]['functions'].append(func_info)
        
        return dict(modules)
    
    def _reconstruct_modules(self, modules: Dict, imports: Dict, monoscript: str) -> Dict[str, ModuleInfo]:
        """Reconstruct individual module files"""
        reconstructed = {}
        
        for module_name, components in modules.items():
            # Build module content
            content_parts = []
            
            # Add module docstring
            content_parts.append(f'"""\n{module_name.title()} module\nReconstructed from monoscript\n"""\n')
            
            # Add relevant imports
            module_imports = self._get_module_imports(components, imports)
            if module_imports:
                content_parts.append('\n'.join(module_imports))
                content_parts.append('\n')
            
            # Add classes
            for class_info in components['classes']:
                if class_info.get('source'):
                    content_parts.append(class_info['source'])
                    content_parts.append('\n\n')
            
            # Add functions
            for func_info in components['functions']:
                if func_info.get('source'):
                    content_parts.append(func_info['source'])
                    content_parts.append('\n\n')
            
            # Create ModuleInfo
            module_info = ModuleInfo(
                name=f"{module_name}.py",
                imports=module_imports,
                classes=[c['name'] for c in components['classes']],
                functions=[f['name'] for f in components['functions']],
                content='\n'.join(content_parts),
                dependencies=self._identify_dependencies(components)
            )
            
            reconstructed[module_name] = module_info
        
        return reconstructed
    
    def _get_module_imports(self, components: Dict, imports: Dict) -> List[str]:
        """Determine which imports are needed for a module"""
        needed_imports = []
        
        # Analyze what's used in the module
        used_modules = set()
        
        for class_info in components.get('classes', []):
            # Check bases and decorators
            for base in class_info.get('bases', []):
                if '.' in base:
                    used_modules.add(base.split('.')[0])
        
        for func_info in components.get('functions', []):
            # Check return types and arguments
            if func_info.get('returns'):
                if '.' in func_info['returns']:
                    used_modules.add(func_info['returns'].split('.')[0])
        
        # Add standard imports that are commonly needed
        needed_imports.extend(imports.get('standard', []))
        
        # Add specific imports based on usage
        for imp in imports.get('third_party', []):
            for module in used_modules:
                if module in imp:
                    needed_imports.append(imp)
                    break
        
        return list(set(needed_imports))
    
    def _identify_dependencies(self, components: Dict) -> List[str]:
        """Identify dependencies between modules"""
        dependencies = set()
        
        for class_info in components.get('classes', []):
            for base in class_info.get('bases', []):
                if base and base not in ['object', 'ABC']:
                    dependencies.add(base)
        
        return list(dependencies)
    
    def validate_decomposition(self, original_files: Dict[str, str], decomposed: Dict[str, ModuleInfo]) -> Dict:
        """
        Validate that decomposition preserves essential structure
        
        Args:
            original_files: Original file contents
            decomposed: Decomposed modules
            
        Returns:
            Validation report
        """
        report = {
            'files_matched': 0,
            'files_missing': [],
            'files_extra': [],
            'classes_preserved': 0,
            'functions_preserved': 0,
            'structure_intact': True
        }
        
        # Check file mapping
        original_names = set(original_files.keys())
        decomposed_names = set(f"{m}.py" for m in decomposed.keys())
        
        report['files_matched'] = len(original_names & decomposed_names)
        report['files_missing'] = list(original_names - decomposed_names)
        report['files_extra'] = list(decomposed_names - original_names)
        
        # Check content preservation
        for module_name, module_info in decomposed.items():
            report['classes_preserved'] += len(module_info.classes)
            report['functions_preserved'] += len(module_info.functions)
        
        # Overall assessment
        if report['files_missing'] or report['classes_preserved'] == 0:
            report['structure_intact'] = False
        
        return report


def demo_decomposer():
    """Demonstrate monoscript decomposition"""
    
    # Sample monoscript (compressed code)
    monoscript = '''#!/usr/bin/env python3
"""
Compressed monoscript combining multiple modules
"""

import os
import sys
import json
from typing import List, Dict, Optional

class DataModel:
    """Model for data storage"""
    def __init__(self, name: str):
        self.name = name
        self.items = []
    
    def add_item(self, item: str):
        self.items.append(item)
    
    def get_items(self) -> List[str]:
        return self.items

class ConfigManager:
    """Manages configuration"""
    def __init__(self):
        self.config = {}
    
    def load_config(self, path: str):
        with open(path) as f:
            self.config = json.load(f)
    
    def get_setting(self, key: str):
        return self.config.get(key)

def validate_input(data: str) -> bool:
    """Validate input data"""
    return bool(data and len(data) < 1000)

def process_data(items: List[str]) -> List[Dict]:
    """Process data items"""
    results = []
    for item in items:
        if validate_input(item):
            results.append({'item': item, 'valid': True})
    return results

def load_file(path: str) -> str:
    """Load file contents"""
    with open(path) as f:
        return f.read()

def save_file(path: str, content: str):
    """Save content to file"""
    with open(path, 'w') as f:
        f.write(content)

class TestDataModel:
    """Test class for DataModel"""
    def test_add_item(self):
        model = DataModel("test")
        model.add_item("item1")
        assert len(model.items) == 1
'''
    
    print("🔬 MONOSCRIPT DECOMPOSER DEMO")
    print("=" * 70)
    
    # Initialize decomposer
    decomposer = MonoscriptDecomposer(debug=True)
    
    # Decompose the monoscript
    print("\n📦 Decomposing monoscript...")
    modules = decomposer.decompose(monoscript)
    
    # Display results
    print("\n📁 Reconstructed Modules:")
    print("-" * 70)
    
    for module_name, module_info in modules.items():
        print(f"\n📄 {module_info.name}")
        print(f"   Classes: {', '.join(module_info.classes) if module_info.classes else 'None'}")
        print(f"   Functions: {', '.join(module_info.functions) if module_info.functions else 'None'}")
        print(f"   Dependencies: {', '.join(module_info.dependencies) if module_info.dependencies else 'None'}")
        print(f"   Size: {len(module_info.content)} chars")
        
        # Show first few lines
        print(f"\n   Preview:")
        lines = module_info.content.split('\n')[:10]
        for line in lines:
            print(f"     {line}")
        content_lines = module_info.content.split('\n')
        if len(content_lines) > 10:
            print(f"     ... ({len(content_lines) - 10} more lines)")
    
    # Validation
    print("\n✅ Decomposition Summary:")
    print(f"   Total modules created: {len(modules)}")
    print(f"   Total classes recovered: {sum(len(m.classes) for m in modules.values())}")
    print(f"   Total functions recovered: {sum(len(m.functions) for m in modules.values())}")
    
    print("\n🎯 Module Organization:")
    for module_name in modules:
        print(f"   • {module_name}: {modules[module_name].name}")


if __name__ == "__main__":
    demo_decomposer()
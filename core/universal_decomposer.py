#!/usr/bin/env python3
"""
Universal Monoscript Decomposer
Attempts to intelligently decompose ANY monoscript without a manifest
Realistic about limitations - focuses on useful decomposition, not perfect recovery
"""

import re
import ast
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass
from collections import defaultdict
import hashlib


@dataclass
class CodeUnit:
    """Represents a logical unit of code"""
    name: str
    type: str  # 'class', 'function', 'method', 'import', 'global'
    content: str
    start_line: int
    end_line: int
    dependencies: Set[str]
    language: str


class UniversalMonoscriptDecomposer:
    """
    Best-effort decomposition of arbitrary monoscripts
    Realistic about what's possible vs impossible
    """
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.language_patterns = {
            'python': {
                'class': re.compile(r'^class\s+(\w+)', re.MULTILINE),
                'function': re.compile(r'^def\s+(\w+)', re.MULTILINE),
                'import': re.compile(r'^(?:from\s+\S+\s+)?import\s+', re.MULTILINE),
                'file_marker': re.compile(r'#\s*(?:===|File:|Module:|From:)\s*([\w/\.]+)', re.IGNORECASE),
                'module_marker': re.compile(r'#\s*={3,}\s*([\w/\.]+)\s*={3,}')
            },
            'javascript': {
                'class': re.compile(r'^(?:export\s+)?class\s+(\w+)', re.MULTILINE),
                'function': re.compile(r'^(?:export\s+)?(?:async\s+)?function\s+(\w+)', re.MULTILINE),
                'arrow_func': re.compile(r'^(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?\([^)]*\)\s*=>', re.MULTILINE),
                'import': re.compile(r'^(?:import|const.*require)', re.MULTILINE),
                'file_marker': re.compile(r'//\s*(?:File:|Module:|From:)\s*([\w/\.]+)', re.IGNORECASE)
            },
            'java': {
                'class': re.compile(r'^(?:public\s+)?class\s+(\w+)', re.MULTILINE),
                'interface': re.compile(r'^(?:public\s+)?interface\s+(\w+)', re.MULTILINE),
                'method': re.compile(r'^(?:\s{4,})?(?:public|private|protected)\s+\w+\s+(\w+)\s*\(', re.MULTILINE),
                'package': re.compile(r'^package\s+([\w\.]+)', re.MULTILINE),
                'import': re.compile(r'^import\s+', re.MULTILINE)
            }
        }
        
        # Heuristic thresholds
        self.MIN_MODULE_SIZE = 20  # lines
        self.MAX_MODULE_SIZE = 500  # lines
        self.COHESION_THRESHOLD = 0.3  # minimum cohesion score
    
    def decompose(self, monoscript: str, hint_language: str = None) -> Dict[str, str]:
        """
        Main decomposition entry point
        Returns dict of module_name -> module_content
        """
        
        if self.verbose:
            print("\n🔍 UNIVERSAL DECOMPOSER")
            print("=" * 60)
        
        # Step 1: Detect language
        language = hint_language or self.detect_language(monoscript)
        if self.verbose:
            print(f"   Detected language: {language}")
        
        # Step 2: Check for explicit file markers
        if self.has_file_markers(monoscript, language):
            if self.verbose:
                print("   ✅ Found file markers - using marker-based decomposition")
            return self.decompose_by_markers(monoscript, language)
        
        # Step 3: Try class-based decomposition
        if self.has_clear_class_structure(monoscript, language):
            if self.verbose:
                print("   📦 Found class structure - using class-based decomposition")
            return self.decompose_by_classes(monoscript, language)
        
        # Step 4: Fall back to heuristic decomposition
        if self.verbose:
            print("   🎯 Using heuristic-based decomposition")
        return self.decompose_by_heuristics(monoscript, language)
    
    def detect_language(self, code: str) -> str:
        """Detect primary language of monoscript"""
        
        scores = {
            'python': 0,
            'javascript': 0,
            'java': 0
        }
        
        # Python indicators
        if 'def ' in code:
            scores['python'] += 10
        if 'self.' in code:
            scores['python'] += 5
        if '__init__' in code:
            scores['python'] += 10
        if 'import numpy' in code or 'import pandas' in code:
            scores['python'] += 15
        
        # JavaScript indicators
        if 'function(' in code or '=>' in code:
            scores['javascript'] += 10
        if 'const ' in code or 'let ' in code:
            scores['javascript'] += 5
        if 'require(' in code or 'export ' in code:
            scores['javascript'] += 10
        if '.then(' in code or 'async ' in code:
            scores['javascript'] += 5
        
        # Java indicators
        if 'public class' in code:
            scores['java'] += 15
        if 'public static void' in code:
            scores['java'] += 10
        if 'System.out.println' in code:
            scores['java'] += 10
        if '@Override' in code:
            scores['java'] += 5
        
        # Return highest scoring language
        return max(scores.items(), key=lambda x: x[1])[0]
    
    def has_file_markers(self, code: str, language: str) -> bool:
        """Check if code has explicit file/module markers"""
        
        patterns = self.language_patterns.get(language, {})
        if 'file_marker' in patterns:
            return bool(patterns['file_marker'].search(code))
        if 'module_marker' in patterns:
            return bool(patterns['module_marker'].search(code))
        return False
    
    def has_clear_class_structure(self, code: str, language: str) -> bool:
        """Check if code has clear class-based organization"""
        
        patterns = self.language_patterns.get(language, {})
        if 'class' not in patterns:
            return False
        
        classes = patterns['class'].findall(code)
        return len(classes) >= 2  # At least 2 classes to decompose
    
    def decompose_by_markers(self, code: str, language: str) -> Dict[str, str]:
        """Decompose using explicit file/module markers"""
        
        modules = {}
        patterns = self.language_patterns.get(language, {})
        
        # Look for module markers
        if 'module_marker' in patterns:
            sections = patterns['module_marker'].split(code)
            
            for i in range(1, len(sections), 2):
                if i >= len(sections):
                    break
                module_name = sections[i].strip()
                module_content = sections[i + 1] if i + 1 < len(sections) else ""
                
                if module_content.strip():
                    # Clean up module name
                    if '.' not in module_name:
                        module_name += '.py' if language == 'python' else '.js'
                    modules[module_name] = module_content.strip()
        
        # Look for file markers
        if not modules and 'file_marker' in patterns:
            lines = code.split('\n')
            current_module = None
            current_content = []
            
            for line in lines:
                match = patterns['file_marker'].search(line)
                if match:
                    # Save previous module
                    if current_module and current_content:
                        modules[current_module] = '\n'.join(current_content)
                    
                    # Start new module
                    current_module = match.group(1)
                    if '.' not in current_module:
                        current_module += '.py' if language == 'python' else '.js'
                    current_content = []
                elif current_module:
                    current_content.append(line)
            
            # Save last module
            if current_module and current_content:
                modules[current_module] = '\n'.join(current_content)
        
        return modules if modules else {'monoscript.py': code}
    
    def decompose_by_classes(self, code: str, language: str) -> Dict[str, str]:
        """Decompose by grouping related classes"""
        
        modules = {}
        patterns = self.language_patterns.get(language, {})
        
        if 'class' not in patterns:
            return {'monoscript.py': code}
        
        # Parse code into units
        units = self.parse_code_units(code, language)
        
        # Group by class and related functions
        class_groups = defaultdict(list)
        standalone_functions = []
        imports = []
        
        for unit in units:
            if unit.type == 'class':
                class_groups[unit.name].append(unit)
            elif unit.type == 'function':
                # Try to associate with a class
                associated = False
                for class_name in class_groups:
                    if class_name.lower() in unit.name.lower():
                        class_groups[class_name].append(unit)
                        associated = True
                        break
                if not associated:
                    standalone_functions.append(unit)
            elif unit.type == 'import':
                imports.append(unit)
        
        # Create modules from groups
        for class_name, group_units in class_groups.items():
            module_name = f"{class_name.lower()}.py"
            module_content = self.reconstruct_module(group_units, imports)
            modules[module_name] = module_content
        
        # Create utils module for standalone functions
        if standalone_functions:
            modules['utils.py'] = self.reconstruct_module(standalone_functions, imports)
        
        # Handle remaining code
        if not modules:
            modules['monoscript.py'] = code
        
        return modules
    
    def decompose_by_heuristics(self, code: str, language: str) -> Dict[str, str]:
        """Use semantic clustering and heuristics"""
        
        # Parse into units
        units = self.parse_code_units(code, language)
        
        if not units:
            return {'monoscript.py': code}
        
        # Build dependency graph
        dependencies = self.analyze_dependencies(units)
        
        # Cluster by cohesion
        clusters = self.cluster_by_cohesion(units, dependencies)
        
        # Generate modules
        modules = {}
        for i, cluster in enumerate(clusters):
            module_name = self.infer_module_name(cluster) or f"module_{i}.py"
            module_content = self.reconstruct_module(cluster, [])
            modules[module_name] = module_content
        
        return modules if modules else {'monoscript.py': code}
    
    def parse_code_units(self, code: str, language: str) -> List[CodeUnit]:
        """Parse code into logical units"""
        
        units = []
        patterns = self.language_patterns.get(language, {})
        lines = code.split('\n')
        
        # Extract classes
        if 'class' in patterns:
            for match in patterns['class'].finditer(code):
                class_name = match.group(1)
                start_line = code[:match.start()].count('\n')
                
                # Find class end (next class or end of file)
                next_class = patterns['class'].search(code, match.end())
                if next_class:
                    end_line = code[:next_class.start()].count('\n')
                else:
                    end_line = len(lines)
                
                content = '\n'.join(lines[start_line:end_line])
                
                unit = CodeUnit(
                    name=class_name,
                    type='class',
                    content=content,
                    start_line=start_line,
                    end_line=end_line,
                    dependencies=self.extract_dependencies(content),
                    language=language
                )
                units.append(unit)
        
        # Extract standalone functions
        if 'function' in patterns:
            for match in patterns['function'].finditer(code):
                func_name = match.group(1)
                start_line = code[:match.start()].count('\n')
                
                # Check if inside a class
                inside_class = False
                for unit in units:
                    if unit.type == 'class' and start_line >= unit.start_line and start_line < unit.end_line:
                        inside_class = True
                        break
                
                if not inside_class:
                    # Find function end (next function/class or end)
                    next_func = patterns['function'].search(code, match.end())
                    if next_func:
                        end_line = code[:next_func.start()].count('\n')
                    else:
                        end_line = min(start_line + 50, len(lines))  # Max 50 lines
                    
                    content = '\n'.join(lines[start_line:end_line])
                    
                    unit = CodeUnit(
                        name=func_name,
                        type='function',
                        content=content,
                        start_line=start_line,
                        end_line=end_line,
                        dependencies=self.extract_dependencies(content),
                        language=language
                    )
                    units.append(unit)
        
        return units
    
    def extract_dependencies(self, code: str) -> Set[str]:
        """Extract what this code depends on"""
        
        deps = set()
        
        # Look for function calls
        func_calls = re.findall(r'(\w+)\s*\(', code)
        deps.update(func_calls)
        
        # Look for class instantiations
        class_uses = re.findall(r'(\w+)\s*\(.*?\)', code)
        deps.update(class_uses)
        
        # Look for imports
        imports = re.findall(r'(?:from\s+(\S+)|import\s+(\S+))', code)
        for imp in imports:
            deps.update(filter(None, imp))
        
        return deps
    
    def analyze_dependencies(self, units: List[CodeUnit]) -> Dict[str, Set[str]]:
        """Build dependency graph between units"""
        
        dependencies = {}
        unit_names = {unit.name for unit in units}
        
        for unit in units:
            dependencies[unit.name] = set()
            
            # Check which other units this one references
            for other_unit in units:
                if other_unit.name != unit.name:
                    if other_unit.name in unit.dependencies:
                        dependencies[unit.name].add(other_unit.name)
                    # Also check if content references the other unit
                    if other_unit.name in unit.content:
                        dependencies[unit.name].add(other_unit.name)
        
        return dependencies
    
    def cluster_by_cohesion(self, units: List[CodeUnit], dependencies: Dict) -> List[List[CodeUnit]]:
        """Group units that have high cohesion"""
        
        clusters = []
        processed = set()
        
        for unit in units:
            if unit.name in processed:
                continue
            
            # Start a new cluster
            cluster = [unit]
            processed.add(unit.name)
            
            # Add strongly connected units
            for other_unit in units:
                if other_unit.name in processed:
                    continue
                
                # Calculate cohesion score
                cohesion = self.calculate_cohesion(unit, other_unit, dependencies)
                
                if cohesion > self.COHESION_THRESHOLD:
                    cluster.append(other_unit)
                    processed.add(other_unit.name)
            
            clusters.append(cluster)
        
        return clusters
    
    def calculate_cohesion(self, unit1: CodeUnit, unit2: CodeUnit, dependencies: Dict) -> float:
        """Calculate cohesion score between two units"""
        
        score = 0.0
        
        # Check mutual dependencies
        if unit2.name in dependencies.get(unit1.name, set()):
            score += 0.3
        if unit1.name in dependencies.get(unit2.name, set()):
            score += 0.3
        
        # Check naming similarity
        if unit1.name.lower() in unit2.name.lower() or unit2.name.lower() in unit1.name.lower():
            score += 0.2
        
        # Check shared dependencies
        shared_deps = unit1.dependencies & unit2.dependencies
        if shared_deps:
            score += min(len(shared_deps) * 0.1, 0.3)
        
        return min(score, 1.0)
    
    def infer_module_name(self, units: List[CodeUnit]) -> Optional[str]:
        """Try to infer a reasonable module name"""
        
        if not units:
            return None
        
        # If there's a dominant class
        classes = [u for u in units if u.type == 'class']
        if classes:
            return f"{classes[0].name.lower()}.py"
        
        # Look for common prefixes
        names = [u.name for u in units]
        if names:
            # Find common prefix
            prefix = names[0]
            for name in names[1:]:
                while not name.startswith(prefix):
                    prefix = prefix[:-1]
                    if not prefix:
                        break
            
            if prefix and len(prefix) > 2:
                return f"{prefix.lower()}.py"
        
        # Look for functional patterns
        func_names = [u.name for u in units if u.type == 'function']
        if all('test' in n.lower() for n in func_names):
            return "tests.py"
        if all('util' in n.lower() or 'helper' in n.lower() for n in func_names):
            return "utils.py"
        if all('handler' in n.lower() for n in func_names):
            return "handlers.py"
        
        return None
    
    def reconstruct_module(self, units: List[CodeUnit], imports: List[CodeUnit]) -> str:
        """Reconstruct module content from units"""
        
        lines = []
        
        # Add imports first
        import_lines = []
        for unit in imports:
            import_lines.append(unit.content)
        
        # Also extract imports from units
        for unit in units:
            for line in unit.content.split('\n'):
                if line.strip().startswith('import ') or line.strip().startswith('from '):
                    if line not in import_lines:
                        import_lines.append(line)
        
        if import_lines:
            lines.extend(import_lines)
            lines.append('')
        
        # Add units
        for unit in sorted(units, key=lambda u: (u.type != 'class', u.start_line)):
            lines.append(unit.content)
            lines.append('')
        
        return '\n'.join(lines)
    
    def get_decomposition_confidence(self, modules: Dict[str, str]) -> float:
        """Estimate confidence in decomposition quality"""
        
        if not modules:
            return 0.0
        
        confidence = 0.5  # Base confidence
        
        # Higher confidence if multiple modules found
        if len(modules) > 1:
            confidence += 0.2
        
        # Higher confidence if modules have meaningful names
        if not any('module_' in name for name in modules.keys()):
            confidence += 0.2
        
        # Lower confidence if one huge module
        sizes = [len(content) for content in modules.values()]
        if max(sizes) > sum(sizes) * 0.8:
            confidence -= 0.3
        
        return max(0.0, min(1.0, confidence))


def demo_universal_decomposer():
    """Demonstrate the universal decomposer"""
    
    # Test monoscript without markers
    monoscript = """import os
import sys
import json
from typing import List, Dict

class DataProcessor:
    def __init__(self):
        self.data = []
    
    def process(self, item):
        return item.upper()

class FileHandler:
    def __init__(self, path):
        self.path = path
    
    def read(self):
        with open(self.path) as f:
            return f.read()
    
    def write(self, content):
        with open(self.path, 'w') as f:
            f.write(content)

def validate_data(data):
    return isinstance(data, dict)

def transform_data(data):
    if validate_data(data):
        return {k.upper(): v for k, v in data.items()}
    return None

def main():
    processor = DataProcessor()
    handler = FileHandler('data.txt')
    data = {'key': 'value'}
    
    if validate_data(data):
        result = processor.process(str(data))
        handler.write(result)

if __name__ == "__main__":
    main()
"""
    
    print("🔬 UNIVERSAL DECOMPOSER DEMO")
    print("=" * 70)
    
    decomposer = UniversalMonoscriptDecomposer(verbose=True)
    
    # Decompose
    modules = decomposer.decompose(monoscript)
    
    print(f"\n📂 Decomposed into {len(modules)} modules:")
    for name, content in modules.items():
        lines = content.count('\n') + 1
        print(f"   - {name}: {lines} lines, {len(content)} chars")
    
    # Show confidence
    confidence = decomposer.get_decomposition_confidence(modules)
    print(f"\n🎯 Decomposition confidence: {confidence:.1%}")
    
    # Show limitations
    print("\n⚠️ LIMITATIONS:")
    print("   - Cannot recover original file structure")
    print("   - Module boundaries are best guesses")
    print("   - Import paths may need adjustment")
    print("   - Success depends on code organization")
    
    print("\n✅ WHAT WORKS:")
    print("   - Identifies logical code units")
    print("   - Groups related functionality")
    print("   - Preserves code structure")
    print("   - Useful for debugging/analysis")
    
    return modules


if __name__ == "__main__":
    modules = demo_universal_decomposer()
    
    # Show one module
    if modules:
        first_module = list(modules.keys())[0]
        print(f"\n📄 Sample module ({first_module}):")
        print("-" * 70)
        print(modules[first_module][:500] + "..." if len(modules[first_module]) > 500 else modules[first_module])
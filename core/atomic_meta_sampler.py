#!/usr/bin/env python3
"""
Atomic Meta-Sampler for HydraCompress
Preserves complete, syntactically valid code units - never breaks mid-expression
"""

import ast
import re
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass


@dataclass
class AtomicUnit:
    """Represents a complete, indivisible code unit"""
    unit_type: str  # 'class', 'function', 'import', 'constant', etc.
    content: str
    size: int
    priority: int  # 1=critical, 2=important, 3=nice-to-have
    is_complete: bool
    

class AtomicMetaSampler:
    """
    Meta-sampler that preserves complete atomic units of code
    Never produces broken syntax or incomplete expressions
    """
    
    def __init__(self):
        self.min_preservation = 0.2  # 20% minimum
        self.max_compression = 30.0  # 30x max
        
        # Priority weights for different code elements
        self.priorities = {
            'imports': 1,
            'class_definition': 1,
            'init_method': 1,
            'main_function': 1,
            'critical_method': 2,
            'regular_method': 3,
            'helper_function': 3,
            'constant': 3
        }
    
    def meta_sample(self, content: str, target_ratio: float = 0.2) -> Tuple[str, Dict]:
        """
        Extract complete atomic units preserving at least target_ratio
        
        Returns:
            sampled_code: Valid, syntactically correct Python code
            patterns: Dictionary of extracted patterns
        """
        # Parse into atomic units
        units = self._extract_atomic_units(content)
        
        # Sort by priority and size
        units.sort(key=lambda u: (u.priority, -u.size))
        
        # Select units to preserve
        selected = self._select_units(units, content, target_ratio)
        
        # Build valid Python output
        output = self._build_valid_output(selected)
        
        # Extract patterns from non-selected units
        patterns = self._extract_patterns_from_remaining(units, selected)
        
        return output, patterns
    
    def _extract_atomic_units(self, content: str) -> List[AtomicUnit]:
        """Extract complete, atomic code units"""
        units = []
        
        # Try to parse as valid Python
        try:
            tree = ast.parse(content)
        except SyntaxError:
            # Fallback to line-based extraction
            return self._extract_atomic_units_fallback(content)
        
        # Extract imports (always complete)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                import_str = ast.get_source_segment(content, node)
                if import_str:
                    units.append(AtomicUnit(
                        unit_type='imports',
                        content=import_str,
                        size=len(import_str),
                        priority=1,
                        is_complete=True
                    ))
        
        # Extract classes with their methods
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_units = self._extract_class_units(node, content)
                units.extend(class_units)
        
        # Extract standalone functions
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                func_str = ast.get_source_segment(content, node)
                if func_str:
                    # Determine if it's critical
                    priority = 1 if node.name in ['main', 'run', 'process'] else 3
                    
                    units.append(AtomicUnit(
                        unit_type='main_function' if priority == 1 else 'helper_function',
                        content=func_str,
                        size=len(func_str),
                        priority=priority,
                        is_complete=True
                    ))
        
        return units
    
    def _extract_class_units(self, class_node: ast.ClassDef, content: str) -> List[AtomicUnit]:
        """Extract a class as atomic units"""
        units = []
        
        # Get class definition line
        class_signature = self._get_class_signature(class_node, content)
        units.append(AtomicUnit(
            unit_type='class_definition',
            content=class_signature,
            size=len(class_signature),
            priority=1,
            is_complete=True
        ))
        
        # Extract methods as complete units
        for item in class_node.body:
            if isinstance(item, ast.FunctionDef):
                method_str = ast.get_source_segment(content, item)
                if not method_str:
                    continue
                
                # Ensure the method is complete
                if self._is_complete_method(method_str):
                    # Determine priority
                    if item.name == '__init__':
                        priority = 1
                    elif item.name.startswith('_'):
                        priority = 3
                    else:
                        priority = 2
                    
                    units.append(AtomicUnit(
                        unit_type='init_method' if item.name == '__init__' else 'critical_method',
                        content=method_str,
                        size=len(method_str),
                        priority=priority,
                        is_complete=True
                    ))
                else:
                    # Just keep the signature
                    sig = self._get_method_signature(item, content)
                    units.append(AtomicUnit(
                        unit_type='regular_method',
                        content=sig + "\n        pass",
                        size=len(sig) + 10,
                        priority=3,
                        is_complete=True
                    ))
        
        return units
    
    def _is_complete_method(self, method_str: str) -> bool:
        """Check if a method string is complete and valid"""
        # Check for problematic patterns
        if '{...}' in method_str:
            return False  # Contains placeholder
        
        # Check for incomplete strings
        if method_str.count('"""') % 2 != 0:
            return False  # Unclosed docstring
        if method_str.count("'''") % 2 != 0:
            return False  # Unclosed docstring
        
        # Check for incomplete regex patterns
        if "r'" in method_str or 'r"' in method_str:
            # Count quotes after r
            for match in re.finditer(r'r["\']', method_str):
                quote = match.group()[-1]
                rest = method_str[match.end():]
                # Find closing quote
                if quote not in rest or rest.index(quote) > 200:
                    return False  # Likely incomplete regex
        
        # Check for common signs of completeness
        lines = method_str.split('\n')
        
        # Must have at least def line and body
        if len(lines) < 2:
            return False
        
        # Check for balanced brackets/parens
        open_parens = method_str.count('(')
        close_parens = method_str.count(')')
        if open_parens != close_parens:
            return False
        
        # Check for return/pass/raise (signs of complete implementation)
        has_body = any(keyword in method_str for keyword in ['return ', 'pass', 'raise ', 'yield '])
        
        return has_body
    
    def _get_class_signature(self, node: ast.ClassDef, content: str) -> str:
        """Get complete class signature"""
        try:
            lines = content.split('\n')
            class_line = lines[node.lineno - 1]
            
            # Include decorators if present
            decorators = []
            for dec in node.decorator_list:
                dec_str = ast.get_source_segment(content, dec)
                if dec_str:
                    decorators.append('@' + dec_str)
            
            if decorators:
                return '\n'.join(decorators) + '\n' + class_line + ':'
            
            # Include base classes
            if node.bases:
                bases_str = ', '.join([ast.get_source_segment(content, base) or 'object' 
                                      for base in node.bases])
                return f"class {node.name}({bases_str}):"
            
            return f"class {node.name}:"
            
        except:
            return f"class {node.name}:"
    
    def _get_method_signature(self, node: ast.FunctionDef, content: str) -> str:
        """Get complete method signature"""
        try:
            lines = content.split('\n')
            start_line = lines[node.lineno - 1].strip()
            
            # Handle multi-line signatures
            if not start_line.endswith(':'):
                signature_lines = [start_line]
                for i in range(node.lineno, min(node.lineno + 5, len(lines))):
                    line = lines[i].strip()
                    signature_lines.append(line)
                    if ':' in line:
                        break
                return ' '.join(signature_lines)
            
            return start_line
            
        except:
            return f"def {node.name}():"
    
    def _select_units(self, units: List[AtomicUnit], 
                     original: str, 
                     target_ratio: float) -> List[AtomicUnit]:
        """Select atomic units to preserve"""
        selected = []
        current_size = 0
        original_size = len(original)
        target_size = int(original_size * target_ratio)
        
        # Always include priority 1 items (imports, class defs, __init__)
        for unit in units:
            if unit.priority == 1:
                selected.append(unit)
                current_size += unit.size
        
        # Add priority 2 items if space allows
        for unit in units:
            if unit.priority == 2 and current_size < target_size:
                selected.append(unit)
                current_size += unit.size
        
        # Add priority 3 items to reach target
        for unit in units:
            if unit.priority == 3 and current_size < target_size:
                # For large methods, include just signature
                if unit.size > 200:
                    # Create a stub version
                    lines = unit.content.split('\n')
                    sig = lines[0] if lines else "def unknown():"
                    stub = AtomicUnit(
                        unit_type=unit.unit_type,
                        content=sig + "\n        pass",
                        size=len(sig) + 10,
                        priority=unit.priority,
                        is_complete=True
                    )
                    selected.append(stub)
                    current_size += stub.size
                else:
                    selected.append(unit)
                    current_size += unit.size
        
        # Ensure we have at least the minimum
        if current_size < target_size * 0.9:
            # Add more method bodies
            for unit in units:
                if unit not in selected and unit.is_complete:
                    selected.append(unit)
                    current_size += unit.size
                    if current_size >= target_size:
                        break
        
        return selected
    
    def _build_valid_output(self, units: List[AtomicUnit]) -> str:
        """Build syntactically valid Python from atomic units"""
        output = []
        current_class = None
        
        # Group by type for proper ordering
        imports = []
        classes = {}
        functions = []
        
        for unit in units:
            # Clean up the unit content first
            cleaned_content = self._clean_unit_content(unit.content)
            
            if unit.unit_type == 'imports':
                imports.append(cleaned_content)
            elif unit.unit_type == 'class_definition':
                class_name = re.search(r'class (\w+)', cleaned_content)
                if class_name:
                    current_class = class_name.group(1)
                    classes[current_class] = {
                        'definition': cleaned_content,
                        'methods': []
                    }
            elif unit.unit_type in ['init_method', 'critical_method', 'regular_method']:
                if current_class and current_class in classes:
                    # Properly indent method
                    indented = self._indent_method(cleaned_content)
                    classes[current_class]['methods'].append(indented)
            elif 'function' in unit.unit_type:
                functions.append(cleaned_content)
        
        # Build output in proper order
        if imports:
            output.extend(imports)
            output.append("")  # Empty line after imports
        
        # Add classes with their methods
        for class_name, class_data in classes.items():
            output.append(class_data['definition'])
            if class_data['methods']:
                output.extend(class_data['methods'])
            else:
                output.append("    pass")  # Empty class body
            output.append("")  # Empty line after class
        
        # Add standalone functions
        if functions:
            output.extend(functions)
        
        # Ensure valid Python
        result = '\n'.join(output)
        
        # Validate syntax
        try:
            ast.parse(result)
        except SyntaxError as e:
            # Fix common issues
            result = self._fix_syntax_errors(result)
        
        return result
    
    def _clean_unit_content(self, content: str) -> str:
        """Clean up problematic patterns in unit content"""
        # Replace {...} placeholders with empty dict/set
        content = content.replace('{...}', '{}')
        
        # Fix incomplete regex patterns
        lines = []
        for line in content.split('\n'):
            # Check for incomplete raw strings
            if "r'" in line or 'r"' in line:
                # Count quotes
                for match in re.finditer(r'r["\']', line):
                    quote = match.group()[-1]
                    rest = line[match.end():]
                    if quote not in rest:
                        # Incomplete regex, close it
                        line = line + quote
            lines.append(line)
        
        content = '\n'.join(lines)
        
        # Ensure methods have at least pass
        if 'def ' in content and 'pass' not in content and 'return' not in content:
            lines = content.split('\n')
            if len(lines) > 0 and not lines[-1].strip():
                lines[-1] = '        pass'
            else:
                lines.append('        pass')
            content = '\n'.join(lines)
        
        return content
    
    def _indent_method(self, method_str: str) -> str:
        """Properly indent a method for class body"""
        lines = method_str.split('\n')
        indented = []
        
        for line in lines:
            if line.strip():
                # Check if already indented
                if not line.startswith('    '):
                    indented.append('    ' + line)
                else:
                    indented.append(line)
            else:
                indented.append('')
        
        return '\n'.join(indented)
    
    def _fix_syntax_errors(self, code: str) -> str:
        """Fix common syntax errors in generated code"""
        lines = code.split('\n')
        fixed = []
        in_class = False
        class_has_body = False
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            
            # Track class definitions
            if stripped.startswith('class '):
                if in_class and not class_has_body:
                    # Previous class was empty, add pass
                    fixed.append("    pass")
                in_class = True
                class_has_body = False
                fixed.append(line)
                
            elif in_class and stripped and not stripped.startswith('#'):
                # Class has body
                class_has_body = True
                fixed.append(line)
                
            elif not stripped and in_class:
                # Empty line might signal end of class
                if not class_has_body:
                    fixed.append("    pass")
                    class_has_body = True
                in_class = False
                fixed.append(line)
                
            else:
                fixed.append(line)
        
        # Handle last class if empty
        if in_class and not class_has_body:
            fixed.append("    pass")
        
        return '\n'.join(fixed)
    
    def _extract_patterns_from_remaining(self, 
                                        all_units: List[AtomicUnit], 
                                        selected: List[AtomicUnit]) -> Dict:
        """Extract patterns from non-selected units"""
        patterns = {}
        pattern_id = 0
        
        # Find units that weren't selected
        remaining = [u for u in all_units if u not in selected]
        
        for unit in remaining:
            if unit.size > 50:  # Only pattern-ize substantial code
                pattern_id += 1
                pattern_key = f"@P{pattern_id}"
                patterns[pattern_key] = {
                    'type': unit.unit_type,
                    'content': unit.content,
                    'size': unit.size,
                    'description': self._describe_unit(unit)
                }
        
        return patterns
    
    def _describe_unit(self, unit: AtomicUnit) -> str:
        """Generate description for a code unit"""
        if 'method' in unit.unit_type:
            match = re.search(r'def (\w+)', unit.content)
            if match:
                return f"Method {match.group(1)}"
        elif 'function' in unit.unit_type:
            match = re.search(r'def (\w+)', unit.content)
            if match:
                return f"Function {match.group(1)}"
        elif 'class' in unit.unit_type:
            match = re.search(r'class (\w+)', unit.content)
            if match:
                return f"Class {match.group(1)}"
        
        return unit.unit_type
    
    def _extract_atomic_units_fallback(self, content: str) -> List[AtomicUnit]:
        """Fallback extraction when AST parsing fails"""
        units = []
        lines = content.split('\n')
        
        current_unit = []
        current_type = None
        current_indent = 0
        
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            
            # Calculate indentation
            indent = len(line) - len(line.lstrip())
            
            # Detect unit boundaries
            if stripped.startswith('import ') or stripped.startswith('from '):
                # Complete previous unit
                if current_unit:
                    units.append(self._create_unit(current_unit, current_type))
                # Start new import unit
                current_unit = [line]
                current_type = 'imports'
                current_indent = indent
                
            elif stripped.startswith('class '):
                # Complete previous unit
                if current_unit:
                    units.append(self._create_unit(current_unit, current_type))
                # Start new class unit
                current_unit = [line]
                current_type = 'class_definition'
                current_indent = indent
                
            elif stripped.startswith('def '):
                # Complete previous unit if it's not a class
                if current_type != 'class_definition' and current_unit:
                    units.append(self._create_unit(current_unit, current_type))
                    current_unit = []
                # Add to current unit
                current_unit.append(line)
                if current_type != 'class_definition':
                    current_type = 'function'
                    current_indent = indent
                    
            elif indent > current_indent and current_unit:
                # Part of current unit
                current_unit.append(line)
                
            elif indent <= current_indent and current_unit:
                # End of current unit
                units.append(self._create_unit(current_unit, current_type))
                current_unit = [line]
                current_type = None
                current_indent = indent
            else:
                current_unit.append(line)
        
        # Don't forget last unit
        if current_unit:
            units.append(self._create_unit(current_unit, current_type))
        
        return units
    
    def _create_unit(self, lines: List[str], unit_type: str) -> AtomicUnit:
        """Create an atomic unit from lines"""
        content = '\n'.join(lines)
        
        # Determine priority
        priority = 3
        if unit_type == 'imports':
            priority = 1
        elif unit_type == 'class_definition':
            priority = 1
        elif 'def __init__' in content:
            priority = 1
        elif 'def main' in content or 'def run' in content:
            priority = 1
        elif unit_type == 'function' and len(lines) > 10:
            priority = 2
        
        return AtomicUnit(
            unit_type=unit_type or 'unknown',
            content=content,
            size=len(content),
            priority=priority,
            is_complete=self._is_complete_unit(content)
        )
    
    def _is_complete_unit(self, content: str) -> bool:
        """Check if a unit is complete"""
        # Check for balanced brackets
        if content.count('(') != content.count(')'):
            return False
        if content.count('[') != content.count(']'):
            return False
        if content.count('{') != content.count('}'):
            return False
        
        # Check for common completion indicators
        has_completion = any(keyword in content for keyword in 
                            ['return', 'pass', 'raise', 'yield', 'break', 'continue'])
        
        return has_completion or len(content.split('\n')) <= 3


def test_atomic_meta_sampler():
    """Test the atomic meta-sampler"""
    
    test_code = '''
import os
import re
from typing import Dict, List

class DataProcessor:
    """Process data with patterns"""
    
    def __init__(self):
        self.patterns = {
            'email': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            'url': r'https?://[^\s]+',
            'phone': r'\d{3}-\d{3}-\d{4}'
        }
        self.data = []
    
    def process(self, text: str) -> Dict:
        """Process text and extract patterns"""
        results = {}
        
        for name, pattern in self.patterns.items():
            matches = re.findall(pattern, text)
            results[name] = matches
        
        return results
    
    def validate(self, data: Dict) -> bool:
        """Validate extracted data"""
        if not data:
            return False
        
        # Check each type
        for key, values in data.items():
            if not isinstance(values, list):
                return False
        
        return True
    
    def _internal_helper(self):
        """Internal helper method"""
        return len(self.data)

def main():
    """Main entry point"""
    processor = DataProcessor()
    result = processor.process("Contact: test@example.com or 555-123-4567")
    print(f"Found: {result}")
    
    if processor.validate(result):
        print("Data is valid")

if __name__ == "__main__":
    main()
'''
    
    print("Testing Atomic Meta-Sampler")
    print("=" * 60)
    
    sampler = AtomicMetaSampler()
    sampled, patterns = sampler.meta_sample(test_code, target_ratio=0.2)
    
    print("Original size:", len(test_code))
    print("Sampled size:", len(sampled))
    print(f"Preservation: {len(sampled)/len(test_code)*100:.1f}%")
    print(f"Patterns extracted: {len(patterns)}")
    
    print("\n" + "=" * 60)
    print("SAMPLED OUTPUT (should be valid Python):")
    print("=" * 60)
    print(sampled)
    
    print("\n" + "=" * 60)
    print("VALIDATION:")
    print("=" * 60)
    
    # Validate the output is valid Python
    try:
        ast.parse(sampled)
        print("✅ Output is valid Python!")
    except SyntaxError as e:
        print(f"❌ Syntax error: {e}")
    
    # Check for problems
    problems = []
    if '{...}' in sampled:
        problems.append("Contains {...} placeholders")
    if re.search(r'\([^)]*$', sampled):
        problems.append("Unclosed parentheses")
    if re.search(r'^.*\|\s*$', sampled, re.MULTILINE):
        problems.append("Incomplete regex patterns")
    
    if problems:
        print("❌ Problems found:")
        for p in problems:
            print(f"   - {p}")
    else:
        print("✅ No incomplete fragments or placeholders!")
    
    return len(problems) == 0


if __name__ == "__main__":
    success = test_atomic_meta_sampler()
    exit(0 if success else 1)
#!/usr/bin/env python3
"""
Meta-Sampling Engine for HydraCompress
Strategic 20% preservation with intelligent pattern extraction
"""

import ast
import re
import hashlib
from typing import Dict, List, Tuple, Set, Optional
from collections import Counter, defaultdict
from dataclasses import dataclass

@dataclass
class MetaPattern:
    """Represents a meta-pattern that can be expanded by LLM"""
    pattern_id: str
    pattern_type: str  # INIT, METHOD, LOGIC, ERROR, etc.
    template: str
    occurrences: int
    parameters: dict
    example: str  # One full example for LLM reference

class MetaSamplingEngine:
    """
    Implements intelligent meta-sampling with 20% preservation
    """
    
    def __init__(self):
        self.preservation_ratios = {
            'class_signatures': 1.0,      # 100% - all class definitions
            'method_signatures': 1.0,      # 100% - all function headers  
            'unique_logic': 1.0,          # 100% - novel algorithms
            'imports': 1.0,               # 100% - all dependencies
            'docstrings': 0.5,            # 50% - key documentation
            'common_patterns': 0.3,       # 30% - repetitive code (increased from 0.1)
            'boilerplate': 0.1,          # 10% - standard code (increased from 0.0)
            'comments': 0.2              # 20% - inline comments
        }
        self.min_preservation = 0.2      # Never go below 20%
        
        self.meta_patterns = {}
        self.pattern_counter = 0
        
    def meta_sample(self, content: str, target_ratio: float = 0.2, task_type: str = 'analyze') -> Tuple[str, Dict[str, MetaPattern]]:
        """
        Extract the critical portion and create patterns for the rest
        
        Args:
            content: Original code content
            target_ratio: Target preservation ratio (default 0.2 = 20%)
            task_type: Task type - 'generate' needs more preservation (30%)
            
        Returns:
            sampled_code: The preserved content with actual implementations
            patterns: Dictionary of meta-patterns (expanded for generation)
        """
        # Override ratio for generation tasks
        if task_type == 'generate':
            target_ratio = max(0.3, target_ratio)  # At least 30% for generation
        # Parse the code structure
        try:
            tree = ast.parse(content)
        except:
            # Fallback for non-Python or invalid syntax
            return self._fallback_sampling(content, target_ratio)
        
        # Extract components
        components = self._extract_components(tree, content)
        
        # Identify patterns in the 80%
        patterns = self._identify_patterns(components)
        
        # Build the 20% meta-sampled version
        sampled = self._build_meta_sample(components, patterns, target_ratio)
        
        return sampled, patterns
    
    def _extract_components(self, tree: ast.AST, content: str) -> Dict:
        """Extract all code components for analysis"""
        components = {
            'imports': [],
            'classes': [],
            'functions': [],
            'methods': [],
            'init_methods': [],
            'property_methods': [],
            'logic_blocks': [],
            'error_handlers': [],
            'docstrings': [],
            'comments': []
        }
        
        # Extract imports
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                import_str = ast.get_source_segment(content, node)
                if import_str:
                    components['imports'].append(import_str)
        
        # Extract classes and their methods
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_info = {
                    'name': node.name,
                    'signature': self._get_class_signature(node, content),
                    'methods': [],
                    'init': None,
                    'properties': []
                }
                
                # Extract methods from the class
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        method_source = ast.get_source_segment(content, item)
                        
                        if item.name == '__init__':
                            class_info['init'] = self._analyze_init(item, method_source)
                            components['init_methods'].append(class_info['init'])
                        elif item.name.startswith(('get_', 'set_', '_get_', '_set_')):
                            components['property_methods'].append({
                                'name': item.name,
                                 'source': method_source,
                                'pattern': 'PROPERTY'
                            })
                        else:
                            method_info = {
                                'name': item.name,
                                'signature': self._get_method_signature(item, content),
                                'has_unique_logic': self._has_unique_logic(item),
                                'source': method_source
                            }
                            class_info['methods'].append(method_info)
                            components['methods'].append(method_info)
                
                components['classes'].append(class_info)
        
        # Extract standalone functions
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                func_source = ast.get_source_segment(content, node)
                components['functions'].append({
                    'name': node.name,
                    'signature': self._get_method_signature(node, content),
                    'source': func_source,
                    'has_unique_logic': self._has_unique_logic(node)
                })
        
        # Extract error handlers
        for node in ast.walk(tree):
            if isinstance(node, ast.Try):
                try_source = ast.get_source_segment(content, node)
                components['error_handlers'].append({
                    'source': try_source,
                    'pattern': self._identify_error_pattern(node)
                })
        
        return components
    
    def _identify_patterns(self, components: Dict) -> Dict[str, MetaPattern]:
        """Identify patterns in the 80% that can be compressed"""
        patterns = {}
        
        # Pattern 1: Standard __init__ methods
        if len(components['init_methods']) > 1:
            init_pattern = self._create_init_pattern(components['init_methods'])
            if init_pattern:
                patterns[init_pattern.pattern_id] = init_pattern
        
        # Pattern 2: Property getters/setters
        if len(components['property_methods']) > 2:
            property_pattern = self._create_property_pattern(components['property_methods'])
            if property_pattern:
                patterns[property_pattern.pattern_id] = property_pattern
        
        # Pattern 3: Error handling blocks
        if len(components['error_handlers']) > 1:
            error_patterns = self._create_error_patterns(components['error_handlers'])
            patterns.update(error_patterns)
        
        # Pattern 4: Common method structures
        method_patterns = self._create_method_patterns(components['methods'])
        patterns.update(method_patterns)
        
        return patterns
    
    def _build_meta_sample(self, components: Dict, patterns: Dict[str, MetaPattern], 
                          target_ratio: float) -> str:
        """Build the meta-sampled version preserving AT LEAST target_ratio of content"""
        
        # Calculate original size
        original_content_parts = []
        # Classes have signatures and method sources
        for c in components.get('classes', []):
            original_content_parts.append(c.get('signature', ''))
            if c.get('init') and c['init'].get('source'):
                original_content_parts.append(c['init']['source'])
            for method in c.get('methods', []):
                if method.get('source'):
                    original_content_parts.append(method['source'])
        # Functions have sources
        for f in components.get('functions', []):
            if 'source' in f:
                original_content_parts.append(f['source'])
        original_content_parts.extend(components.get('imports', []))
        
        original_size = sum(len(part) for part in original_content_parts)
        if original_size == 0:
            return ""
        
        # CRITICAL: Calculate minimum size we MUST preserve
        min_target_size = int(original_size * target_ratio)
        
        sampled_lines = []
        current_size = 0
        
        # Track if we've included a full example for each pattern type
        full_examples_included = set()
        
        # Phase 1: Include essential structure (imports + signatures)
        # Always include imports (100%)
        for imp in components['imports']:
            sampled_lines.append(imp)
            current_size += len(imp) + 1
        if components['imports']:
            sampled_lines.append("")
        
        # Include all class signatures and key methods
        for class_info in components['classes']:
            sampled_lines.append(class_info['signature'])
            current_size += len(class_info['signature']) + 1
            
            # Include init method with MORE detail to reach 20%
            if class_info['init']:
                if class_info['init'].get('is_unique'):
                    # Include unique init methods fully
                    init_source = class_info['init']['source']
                    sampled_lines.append(init_source)
                    current_size += len(init_source) + 1
                else:
                    # Include MORE of standard init to preserve more code
                    init_source = class_info['init'].get('source', '')
                    if init_source:
                        init_lines = init_source.split('\n')
                        # Include at least 50% of init method
                        lines_to_include = max(4, len(init_lines) // 2)
                        for line in init_lines[:lines_to_include]:
                            sampled_lines.append(line)
                            current_size += len(line) + 1
                        if len(init_lines) > lines_to_include:
                            sampled_lines.append(f"        # ... {len(init_lines) - lines_to_include} more lines")
                            current_size += 40
            
            # Include methods with MORE implementation to reach 20%
            for method in class_info['methods']:
                sampled_lines.append(f"    {method['signature']}")
                current_size += len(method['signature']) + 5
                
                # Always include some implementation to reach 20%
                method_source = method.get('source', '')
                if method_source:
                    method_lines = method_source.split('\n')
                    
                    if method['has_unique_logic'] or current_size < min_target_size * 0.8:
                        # For generation, include MORE implementation
                        if target_ratio >= 0.3:  # Generation task
                            lines_to_include = max(10, len(method_lines) // 2)  # At least half for generation
                        else:
                            lines_to_include = max(6, len(method_lines) // 3)  # 1/3 for other tasks
                        
                        for line in method_lines[:lines_to_include]:
                            sampled_lines.append(line)
                            current_size += len(line) + 1
                        if len(method_lines) > lines_to_include:
                            sampled_lines.append(f"        # ... {len(method_lines) - lines_to_include} more lines")
                            current_size += 40
                    else:
                        # For generation, include actual implementation not just signatures
                        if target_ratio >= 0.3:
                            lines_to_include = min(8, len(method_lines))
                        else:
                            lines_to_include = 4
                            
                        for line in method_lines[:lines_to_include]:
                            sampled_lines.append(line)
                            current_size += len(line) + 1
                        if len(method_lines) > lines_to_include:
                            sampled_lines.append("        # ... continues")
                            current_size += 20
            
            sampled_lines.append("")
            current_size += 1
        
        # Include standalone functions with MORE detail
        for func in components['functions']:
            sampled_lines.append(func['signature'])
            current_size += len(func['signature']) + 1
            
            func_source = func.get('source', '')
            if func_source:
                func_lines = func_source.split('\n')
                
                # Include more of functions to reach 20%
                if func['has_unique_logic'] or current_size < min_target_size:
                    lines_to_include = max(8, len(func_lines) // 2)  # At least half
                else:
                    lines_to_include = 5
                
                for line in func_lines[:lines_to_include]:
                    sampled_lines.append(line)
                    current_size += len(line) + 1
                if len(func_lines) > lines_to_include:
                    sampled_lines.append(f"    # ... {len(func_lines) - lines_to_include} more lines")
                    current_size += 40
            
            sampled_lines.append("")
            current_size += 1
        
        # Phase 2: If we haven't reached 20%, add more implementation details
        if current_size < min_target_size:
            additional_needed = min_target_size - current_size
            
            # Add more method implementations
            for class_info in components['classes']:
                if current_size >= min_target_size:
                    break
                    
                for method in class_info['methods']:
                    if current_size >= min_target_size:
                        break
                    
                    # Add more lines from methods we've only partially included
                    if not method.get('fully_included'):
                        method_source = method.get('source', '')
                        if method_source and len(method_source) > 100:
                            extra_lines = method_source.split('\n')[6:12]  # Lines 6-12
                            for line in extra_lines:
                                if line.strip():
                                    sampled_lines.append(f"    # Additional: {line.strip()}")
                                    current_size += len(line) + 20
                                    if current_size >= min_target_size:
                                        break
        
        result = '\n'.join(sampled_lines)
        
        # Verify we met the target
        actual_ratio = len(result) / max(1, original_size)
        if actual_ratio < target_ratio * 0.9:  # Allow 10% tolerance
            print(f"⚠️ Meta-sampling only preserved {actual_ratio:.1%} (target: {target_ratio:.1%})")
        
        return result
    
    def _get_class_signature(self, node: ast.ClassDef, content: str) -> str:
        """Extract class signature line"""
        try:
            # Get the class definition line
            lines = content.split('\n')
            class_line = lines[node.lineno - 1]
            
            # Check for inheritance
            if node.bases:
                bases = ', '.join([ast.get_source_segment(content, base) for base in node.bases])
                return f"class {node.name}({bases}):"
            else:
                return f"class {node.name}:"
        except:
            return f"class {node.name}:"
    
    def _get_method_signature(self, node: ast.FunctionDef, content: str) -> str:
        """Extract method/function signature"""
        try:
            # Get just the def line
            lines = content.split('\n')
            def_line = lines[node.lineno - 1].strip()
            
            # Handle multi-line signatures
            if not def_line.endswith(':'):
                # Look for the closing parenthesis
                for i in range(node.lineno, min(node.lineno + 5, len(lines))):
                    def_line += ' ' + lines[i].strip()
                    if ':' in lines[i]:
                        break
            
            return def_line
        except:
            return f"def {node.name}():"
    
    def _has_unique_logic(self, node: ast.FunctionDef) -> bool:
        """Determine if a function has unique logic worth preserving"""
        # Check for complex logic indicators
        unique_indicators = [
            ast.While,      # While loops often have unique logic
            ast.With,       # Context managers
            ast.Yield,      # Generators
            ast.Lambda,     # Lambda functions
            ast.ListComp,   # List comprehensions
            ast.DictComp,   # Dict comprehensions
            ast.GeneratorExp # Generator expressions
        ]
        
        for child in ast.walk(node):
            if type(child) in unique_indicators:
                return True
        
        # Check for algorithmic complexity (> 10 operations)
        operation_count = sum(1 for _ in ast.walk(node) if isinstance(_, (ast.BinOp, ast.UnaryOp, ast.Compare)))
        if operation_count > 10:
            return True
        
        # Check for multiple conditionals (complex branching)
        if_count = sum(1 for _ in ast.walk(node) if isinstance(_, ast.If))
        if if_count > 3:
            return True
        
        return False
    
    def _analyze_init(self, node: ast.FunctionDef, source: str) -> Dict:
        """Analyze __init__ method for patterns"""
        attributes = []
        is_unique = False
        
        # Extract self.attribute assignments
        for child in ast.walk(node):
            if isinstance(child, ast.Assign):
                for target in child.targets:
                    if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name):
                        if target.value.id == 'self':
                            attributes.append(target.attr)
        
        # Check if it's a standard init or has unique logic
        line_count = len(source.split('\n'))
        if line_count > len(attributes) + 3:  # More than just assignments
            is_unique = True
        
        return {
            'attributes': attributes,
            'is_unique': is_unique,
            'source': source
        }
    
    def _identify_error_pattern(self, node: ast.Try) -> str:
        """Identify the type of error handling pattern"""
        # Check for common patterns
        has_finally = bool(node.finalbody)
        exception_types = []
        
        for handler in node.handlers:
            if handler.type:
                if isinstance(handler.type, ast.Name):
                    exception_types.append(handler.type.id)
        
        if not exception_types:
            return "GENERIC_TRY"
        elif 'Exception' in exception_types:
            return "BROAD_EXCEPTION"
        elif 'ValueError' in exception_types or 'TypeError' in exception_types:
            return "VALIDATION_ERROR"
        elif 'IOError' in exception_types or 'FileNotFoundError' in exception_types:
            return "IO_ERROR"
        else:
            return "SPECIFIC_ERROR"
    
    def _create_init_pattern(self, init_methods: List[Dict]) -> Optional[MetaPattern]:
        """Create a pattern for __init__ methods"""
        if not init_methods:
            return None
        
        # Find common structure
        common_attributes = set(init_methods[0]['attributes'])
        for method in init_methods[1:]:
            common_attributes &= set(method['attributes'])
        
        if common_attributes:
            pattern_id = f"INIT_{self.pattern_counter}"
            self.pattern_counter += 1
            
            return MetaPattern(
                pattern_id=pattern_id,
                pattern_type="INITIALIZATION",
                template="def __init__(self, {args}): self.{attrs} = {values}",
                occurrences=len(init_methods),
                parameters={'common_attrs': list(common_attributes)},
                example=init_methods[0]['source']
            )
        
        return None
    
    def _create_property_pattern(self, property_methods: List[Dict]) -> Optional[MetaPattern]:
        """Create a pattern for property methods"""
        if len(property_methods) < 2:
            return None
        
        pattern_id = f"PROPERTY_{self.pattern_counter}"
        self.pattern_counter += 1
        
        return MetaPattern(
            pattern_id=pattern_id,
            pattern_type="PROPERTY_ACCESS",
            template="def {get_set}_{property}(self, value=None): return/set self.{property}",
            occurrences=len(property_methods),
            parameters={'methods': [m['name'] for m in property_methods]},
            example=property_methods[0]['source']
        )
    
    def _create_error_patterns(self, error_handlers: List[Dict]) -> Dict[str, MetaPattern]:
        """Create patterns for error handling"""
        patterns = {}
        
        # Group by pattern type
        pattern_groups = defaultdict(list)
        for handler in error_handlers:
            pattern_groups[handler['pattern']].append(handler)
        
        for pattern_type, handlers in pattern_groups.items():
            if len(handlers) >= 2:
                pattern_id = f"ERROR_{pattern_type}_{self.pattern_counter}"
                self.pattern_counter += 1
                
                patterns[pattern_id] = MetaPattern(
                    pattern_id=pattern_id,
                    pattern_type=f"ERROR_HANDLING_{pattern_type}",
                    template="try: {action} except {exception}: {handle}",
                    occurrences=len(handlers),
                    parameters={'type': pattern_type},
                    example=handlers[0]['source']
                )
        
        return patterns
    
    def _create_method_patterns(self, methods: List[Dict]) -> Dict[str, MetaPattern]:
        """Create patterns for common method structures"""
        patterns = {}
        
        # Group methods by similarity
        method_groups = self._group_similar_methods(methods)
        
        for group_id, group_methods in method_groups.items():
            if len(group_methods) >= 2:
                pattern_id = f"METHOD_{group_id}_{self.pattern_counter}"
                self.pattern_counter += 1
                
                patterns[pattern_id] = MetaPattern(
                    pattern_id=pattern_id,
                    pattern_type="METHOD_PATTERN",
                    template="def {name}(self, {args}): {common_structure}",
                    occurrences=len(group_methods),
                    parameters={'methods': [m['name'] for m in group_methods]},
                    example=group_methods[0]['source']
                )
        
        return patterns
    
    def _group_similar_methods(self, methods: List[Dict]) -> Dict[str, List[Dict]]:
        """Group methods by structural similarity"""
        groups = defaultdict(list)
        
        for method in methods:
            # Create a signature based on method structure
            # This is simplified - could use more sophisticated similarity metrics
            if not method.get('has_unique_logic'):
                # Group by method name pattern
                if method['name'].startswith('get_'):
                    groups['getter'].append(method)
                elif method['name'].startswith('set_'):
                    groups['setter'].append(method)
                elif method['name'].startswith('is_') or method['name'].startswith('has_'):
                    groups['checker'].append(method)
                elif 'validate' in method['name']:
                    groups['validator'].append(method)
                elif 'process' in method['name'] or 'handle' in method['name']:
                    groups['processor'].append(method)
                else:
                    groups['generic'].append(method)
        
        return dict(groups)
    
    def _find_matching_pattern(self, method: Dict, patterns: Dict[str, MetaPattern]) -> Optional[str]:
        """Find a pattern that matches this method"""
        method_name = method['name']
        
        for pattern_id, pattern in patterns.items():
            if 'methods' in pattern.parameters:
                if method_name in pattern.parameters['methods']:
                    return pattern_id
        
        return None
    
    def _fallback_sampling(self, content: str, target_ratio: float) -> Tuple[str, Dict]:
        """Language-agnostic sampling for any code file"""
        lines = content.split('\n')
        sampled_lines = []
        patterns = {}
        
        # Language-agnostic patterns for common programming constructs
        important_patterns = [
            # Imports/includes (multiple languages)
            r'^\s*(import|from|include|require|use|using|#include)',
            # Class/struct definitions
            r'^\s*(class|struct|interface|trait|type|enum)\s+\w+',
            # Function/method definitions
            r'^\s*(def|function|func|fn|sub|proc|void|int|float|double|string|bool)\s+\w+',
            # Package/module/namespace
            r'^\s*(package|module|namespace)\s+',
            # Variable declarations with types
            r'^\s*(const|let|var|val|final|static)\s+',
            # Control flow
            r'^\s*(if|else|elif|switch|case|for|while|do|try|catch|except)',
        ]
        
        # First pass: include all important lines
        important_lines = []
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue
                
            # Check if line matches any important pattern
            is_important = any(re.match(pattern, line, re.IGNORECASE) 
                             for pattern in important_patterns)
            
            if is_important:
                sampled_lines.append(line)
                important_lines.append(i)
        
        # Second pass: sample additional lines to reach target ratio
        target_lines = int(len(lines) * target_ratio)
        lines_needed = target_lines - len(sampled_lines)
        
        if lines_needed > 0:
            # Sample evenly from remaining lines
            remaining_indices = [i for i in range(len(lines)) 
                               if i not in important_lines]
            
            if remaining_indices:
                step = max(1, len(remaining_indices) // lines_needed)
                for i in range(0, len(remaining_indices), step):
                    if len(sampled_lines) >= target_lines:
                        break
                    sampled_lines.append(lines[remaining_indices[i]])
        
        # Sort sampled lines by original order
        sampled_lines.sort(key=lambda x: lines.index(x) if x in lines else float('inf'))
        
        return '\n'.join(sampled_lines), patterns
    
    def expand_patterns_for_llm(self, sampled_code: str, patterns: Dict[str, MetaPattern]) -> str:
        """
        DEPRECATED: Use prepare_file_with_patterns() and get_global_instructions() instead
        This method adds instructions to EVERY file causing massive duplication
        """
        # Just return the sampled code without instructions
        # Instructions should be added ONCE at the monoscript level
        return sampled_code
    
    def prepare_file_with_patterns(self, sampled_code: str) -> str:
        """
        Prepare individual file content (without instructions)
        """
        # Just return the sampled code - no instructions per file!
        return sampled_code
    
    def get_global_instructions(self, all_patterns: Dict[str, MetaPattern], task_type: str = 'analyze') -> str:
        """
        Get meta-sampling instructions ONCE for the entire monoscript
        """
        if task_type == 'generate':
            instructions = """# HYDRACOMPRESS MONOSCRIPT GENERATION
# IMPORTANT: This is ACTUAL CODE from the HydraCompress compression system
# Task: Combine these working implementations into a complete monoscript
# DO NOT use placeholders or pass statements - use the actual implementations provided

# INSTRUCTIONS:
# 1. All classes and methods shown are REAL implementations
# 2. Preserve all imports and dependencies
# 3. Maintain the exact logic shown - do not simplify
# 4. This is a compression/decompression system that uses patterns
# 5. Create a WORKING script, not skeleton code

"""
        else:
            instructions = """# META-SAMPLING MONOSCRIPT
# This uses strategic code preservation with patterns

"""
            
        if not all_patterns:
            return instructions
            
        instructions += "# PATTERN DEFINITIONS:"
        
        # Group patterns by type for clarity
        pattern_groups = {}
        for pattern_id, pattern in all_patterns.items():
            ptype = pattern.pattern_type
            if ptype not in pattern_groups:
                pattern_groups[ptype] = []
            pattern_groups[ptype].append((pattern_id, pattern))
        
        # Add pattern definitions organized by type
        for ptype, patterns in pattern_groups.items():
            instructions += f"\n# {ptype} Patterns:"
            for pattern_id, pattern in patterns[:3]:  # Show first 3 examples
                instructions += f"\n#   @{pattern_id}: {pattern.template[:60]}..."
        
        instructions += "\n\n# ===== BEGIN CODE ====="
        
        return instructions
#!/usr/bin/env python3
"""
Smart Meta-Sampling Engine
Intelligently selects the RIGHT 20% of code that matters
"""

import ast
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import Counter

@dataclass
class SmartSample:
    """A smart sample with metadata"""
    content: str
    category: str  # 'skeleton', 'unique', 'example', 'pattern'
    importance: float  # 0.0 to 1.0
    tokens_saved: int

class SmartMetaSampler:
    """
    Intelligent meta-sampling that preserves the RIGHT 20%
    """
    
    def __init__(self):
        self.preservation_ratios = {
            'imports': 1.0,           # 100% - always keep
            'class_signatures': 1.0,  # 100% - always keep
            'method_signatures': 1.0, # 100% - always keep
            'unique_algorithms': 0.8, # 80% - mostly keep
            'docstrings': 0.3,       # 30% - selective
            'boilerplate': 0.0       # 0% - never keep
        }
        self.pattern_library = {}
        self.pattern_counter = 0
    
    def smart_sample(self, content: str, target_ratio: float = 0.2, task_type: str = 'generate') -> Tuple[str, Dict[str, str]]:
        """
        Task-specific intelligent sampling to preserve the RIGHT parts
        
        Args:
            content: The code to sample
            target_ratio: How much to preserve (0.2 = 20%)
            task_type: Type of task (generate, debug, troubleshoot, explain)
            
        Returns:
            Tuple of (sampled_content, pattern_dict)
        """
        # Parse the content
        try:
            tree = ast.parse(content)
        except:
            # Fallback for non-parseable content
            return self._fallback_sample(content, target_ratio)
        
        # Calculate budget FIRST
        total_size = len(content)
        target_size = int(total_size * target_ratio)
        
        # TASK-SPECIFIC EXTRACTION
        if task_type in ['debug', 'troubleshoot']:
            # For debug: Focus on error handling and validation
            skeleton = self._extract_skeleton(tree, content)
            error_handling = self._extract_error_handling(tree, content)
            validation = self._extract_validation_logic(tree, content)
            unique_logic = error_handling + '\n' + validation
            patterns, pattern_dict = self._extract_patterns_with_examples(tree, content)
            
            # Debug-specific budget allocation
            skeleton_budget = int(target_size * 0.2)   # 20% for skeleton
            unique_budget = int(target_size * 0.6)     # 60% for error/validation
            pattern_budget = int(target_size * 0.2)    # 20% for patterns
            
        elif task_type == 'explain':
            # For explain: Focus on documentation and structure
            skeleton = self._extract_skeleton_with_docs(tree, content)
            unique_logic = self._extract_docstrings_and_comments(tree, content)
            patterns, pattern_dict = self._extract_patterns_with_examples(tree, content)
            
            # Explain-specific budget allocation
            skeleton_budget = int(target_size * 0.4)   # 40% for documented skeleton
            unique_budget = int(target_size * 0.4)     # 40% for docs/comments
            pattern_budget = int(target_size * 0.2)    # 20% for examples
            
        else:  # 'generate' or default
            # For generation: Focus on signatures and unique implementations
            skeleton = self._extract_skeleton(tree, content)
            unique_logic = self._extract_unique_logic(tree, content)
            patterns, pattern_dict = self._extract_patterns_with_examples(tree, content)
            
            # Generation-specific budget allocation
            skeleton_budget = int(target_size * 0.3)   # 30% for skeleton
            unique_budget = int(target_size * 0.5)     # 50% for unique logic
            pattern_budget = int(target_size * 0.2)    # 20% for pattern examples
        
        # Trim to fit budgets
        skeleton = self._trim_to_budget(skeleton, skeleton_budget)
        unique_logic = self._trim_to_budget(unique_logic, unique_budget)
        patterns = self._trim_to_budget(patterns, pattern_budget)
        
        # Assemble the smart sample
        sampled = self._assemble_smart_sample(skeleton, unique_logic, patterns, pattern_dict)
        
        return sampled, pattern_dict
    
    def _extract_skeleton(self, tree: ast.AST, content: str) -> str:
        """Extract the structural skeleton of the code"""
        skeleton_lines = []
        
        # Get all imports (100% preservation)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                import_line = ast.get_source_segment(content, node)
                if import_line:
                    skeleton_lines.append(import_line)
        
        # Get class and method signatures (100% preservation)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Class signature
                class_line = f"class {node.name}"
                if node.bases:
                    bases = ', '.join(ast.get_source_segment(content, base) or 'object' 
                                    for base in node.bases)
                    class_line += f"({bases})"
                class_line += ":"
                skeleton_lines.append(class_line)
                
                # Method signatures
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        # Get just the signature
                        sig = self._get_function_signature(item, content)
                        skeleton_lines.append(f"    {sig}")
            
            elif isinstance(node, ast.FunctionDef) and node.col_offset == 0:
                # Top-level function signatures
                sig = self._get_function_signature(node, content)
                skeleton_lines.append(sig)
        
        return '\n'.join(skeleton_lines)
    
    def _extract_unique_logic(self, tree: ast.AST, content: str) -> str:
        """Extract unique algorithmic logic"""
        unique_lines = []
        seen_patterns = set()
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Look for unique implementations
                func_source = ast.get_source_segment(content, node)
                if func_source and self._is_unique_logic(func_source, seen_patterns):
                    # Extract just the unique part
                    unique_part = self._extract_unique_part(func_source)
                    if unique_part:
                        unique_lines.append(f"# Unique: {node.name}")
                        unique_lines.append(unique_part)
                        unique_lines.append("")
        
        return '\n'.join(unique_lines)
    
    def _extract_patterns_with_examples(self, tree: ast.AST, content: str) -> Tuple[str, Dict[str, str]]:
        """Extract patterns and provide one example of each"""
        patterns_found = Counter()
        pattern_examples = {}
        pattern_dict = {}
        
        # Common patterns to detect
        patterns = {
            'init_pattern': r'def __init__\(self[^)]*\):[^}]+self\.\w+ = \w+',
            'validation': r'if not \w+:\s+raise \w+Error',
            'iteration': r'for \w+ in \w+:\s+\w+\.\w+\(',
            'transform': r'return \[.+ for .+ in .+\]',
            'getter': r'def get_\w+\(self\):\s+return self\.\w+',
            'setter': r'def set_\w+\(self, \w+\):\s+self\.\w+ = \w+'
        }
        
        content_lines = content.split('\n')
        
        for pattern_name, pattern_regex in patterns.items():
            matches = re.finditer(pattern_regex, content, re.MULTILINE | re.DOTALL)
            for match in matches:
                pattern_text = match.group(0)
                patterns_found[pattern_name] += 1
                
                # Keep first example of each pattern
                if pattern_name not in pattern_examples:
                    pattern_examples[pattern_name] = pattern_text
                    
                    # Create pattern token
                    token = f"@{pattern_name.upper()}"
                    pattern_dict[token] = pattern_text
        
        # Build pattern summary
        pattern_lines = []
        pattern_lines.append("# === PATTERN EXAMPLES ===")
        
        for pattern_name, example in pattern_examples.items():
            count = patterns_found[pattern_name]
            pattern_lines.append(f"\n# {pattern_name} (occurs {count}x)")
            pattern_lines.append(example[:200])  # Limit example size
        
        pattern_lines.append("\n# === PATTERN SUMMARY ===")
        for pattern_name, count in patterns_found.items():
            token = f"@{pattern_name.upper()}"
            pattern_lines.append(f"# {token}: {pattern_name} pattern ({count} occurrences)")
        
        return '\n'.join(pattern_lines), pattern_dict
    
    def _get_function_signature(self, node: ast.FunctionDef, content: str) -> str:
        """Extract just the function signature"""
        sig_parts = [f"def {node.name}("]
        
        # Get arguments
        args = []
        for arg in node.args.args:
            args.append(arg.arg)
        
        sig_parts.append(', '.join(args))
        sig_parts.append(')')
        
        # Add return type if present
        if node.returns:
            return_type = ast.get_source_segment(content, node.returns)
            if return_type:
                sig_parts.append(f" -> {return_type}")
        
        sig_parts.append(':')
        
        return ''.join(sig_parts)
    
    def _is_unique_logic(self, func_source: str, seen_patterns: set) -> bool:
        """Determine if this function contains unique logic"""
        # Simple heuristic: unique if it's not just getters/setters/init
        if any(pattern in func_source for pattern in [
            'def get_', 'def set_', 'def __init__', 
            'return self.', 'self.', '= value'
        ]):
            return False
        
        # Check if we've seen similar pattern
        func_hash = hash(re.sub(r'\w+', 'VAR', func_source))
        if func_hash in seen_patterns:
            return False
        
        seen_patterns.add(func_hash)
        return True
    
    def _extract_unique_part(self, func_source: str) -> str:
        """Extract the unique algorithmic part of a function"""
        lines = func_source.split('\n')
        
        # Skip signature and docstring
        start_idx = 0
        for i, line in enumerate(lines):
            if '"""' in line or "'''" in line:
                continue
            if line.strip() and not line.strip().startswith('def '):
                start_idx = i
                break
        
        # Get the meat of the function (first 10 lines of logic)
        logic_lines = lines[start_idx:start_idx+10]
        
        # Remove excessive indentation
        if logic_lines:
            min_indent = min(len(line) - len(line.lstrip()) 
                           for line in logic_lines if line.strip())
            logic_lines = [line[min_indent:] if len(line) > min_indent else line 
                          for line in logic_lines]
        
        return '\n'.join(logic_lines)
    
    def _trim_to_budget(self, content: str, budget: int) -> str:
        """Trim content to fit within budget"""
        if len(content) <= budget:
            return content
        
        # Smart trimming - try to keep complete statements
        lines = content.split('\n')
        result = []
        current_size = 0
        
        for line in lines:
            if current_size + len(line) + 1 > budget:
                break
            result.append(line)
            current_size += len(line) + 1
        
        if result:
            result.append('# ... (trimmed)')
        
        return '\n'.join(result)
    
    def _extract_error_handling(self, tree: ast.AST, content: str) -> str:
        """Extract error handling code for debug tasks"""
        error_lines = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Try):
                # Get the entire try-except block
                try_source = ast.get_source_segment(content, node)
                if try_source:
                    error_lines.append(try_source)
            elif isinstance(node, ast.Raise):
                # Get raise statements
                raise_source = ast.get_source_segment(content, node)
                if raise_source:
                    error_lines.append(raise_source)
        
        return '\n'.join(error_lines)
    
    def _extract_validation_logic(self, tree: ast.AST, content: str) -> str:
        """Extract validation and conditional logic"""
        validation_lines = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.If):
                # Look for validation patterns
                if_source = ast.get_source_segment(content, node)
                if if_source and any(word in if_source.lower() for word in 
                                    ['not ', 'is none', 'error', 'invalid', 'check', 'validate']):
                    validation_lines.append(if_source[:200])  # First 200 chars
        
        return '\n'.join(validation_lines)
    
    def _extract_skeleton_with_docs(self, tree: ast.AST, content: str) -> str:
        """Extract skeleton including docstrings"""
        skeleton_lines = []
        
        # Get module docstring
        if ast.get_docstring(tree):
            skeleton_lines.append(f'"""{ast.get_docstring(tree)}"""')
        
        # Get all imports
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                import_line = ast.get_source_segment(content, node)
                if import_line:
                    skeleton_lines.append(import_line)
        
        # Get classes with docstrings
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_line = f"class {node.name}:"
                skeleton_lines.append(class_line)
                if ast.get_docstring(node):
                    skeleton_lines.append(f'    """{ast.get_docstring(node)[:100]}..."""')
        
        return '\n'.join(skeleton_lines)
    
    def _extract_docstrings_and_comments(self, tree: ast.AST, content: str) -> str:
        """Extract all documentation and comments"""
        doc_lines = []
        
        # Get all docstrings
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                docstring = ast.get_docstring(node)
                if docstring:
                    doc_lines.append(f"# {node.name}:")
                    doc_lines.append(f'"""{docstring}"""')
        
        # Get inline comments (simple approach)
        for line in content.split('\n'):
            if '#' in line and not line.strip().startswith('#'):
                comment = line[line.index('#'):]
                if len(comment) > 10:  # Meaningful comments
                    doc_lines.append(comment)
        
        return '\n'.join(doc_lines[:50])  # Limit to 50 lines
    
    def _assemble_smart_sample(self, skeleton: str, unique: str, 
                              patterns: str, pattern_dict: Dict[str, str]) -> str:
        """Assemble the final smart sample"""
        sections = []
        
        # Add skeleton
        if skeleton:
            sections.append("# === STRUCTURE ===")
            sections.append(skeleton)
            sections.append("")
        
        # Add unique logic
        if unique:
            sections.append("# === UNIQUE LOGIC ===")
            sections.append(unique)
            sections.append("")
        
        # Add patterns
        if patterns:
            sections.append(patterns)
            sections.append("")
        
        # Add pattern dictionary summary
        if pattern_dict:
            sections.append("# === PATTERNS DEFINED ===")
            for token, _ in pattern_dict.items():
                sections.append(f"# {token}: Available for expansion")
        
        return '\n'.join(sections)
    
    def _fallback_sample(self, content: str, target_ratio: float) -> Tuple[str, Dict[str, str]]:
        """Fallback sampling for non-parseable content"""
        target_size = int(len(content) * target_ratio)
        
        # Take first and last parts
        half_size = target_size // 2
        sampled = content[:half_size] + "\n# ... (content omitted) ...\n" + content[-half_size:]
        
        return sampled, {}
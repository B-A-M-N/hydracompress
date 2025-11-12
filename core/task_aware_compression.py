#!/usr/bin/env python3
"""
Task-Aware Dynamic Compression System
Compresses differently based on what the user is asking for
"""

import re
import ast
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

class TaskType(Enum):
    """Types of tasks the system can handle"""
    GENERATE = "generate"      # Creating new code
    DEBUG = "debug"            # Fixing errors
    TROUBLESHOOT = "troubleshoot"  # Solving problems
    EXPLAIN = "explain"        # Understanding code
    COMBINE = "combine"        # Merging into monoscript
    OPTIMIZE = "optimize"      # Performance improvements

@dataclass
class CompressionMode:
    """Configuration for task-specific compression"""
    preserve_ratio: float           # How much code to keep (0.0-1.0)
    pattern_threshold: float        # When to use patterns vs actual code
    focus_areas: List[str]         # What to prioritize
    max_compression: float         # Maximum compression ratio allowed
    preserve_implementations: bool  # Keep actual code vs placeholders

class TaskAwareCompressionSystem:
    """
    Dynamically adjusts compression based on user intent
    """
    
    def __init__(self):
        self.compression_modes = self._initialize_modes()
        
    def _initialize_modes(self) -> Dict[TaskType, CompressionMode]:
        """Define compression strategies for each task type"""
        return {
            TaskType.GENERATE: CompressionMode(
                preserve_ratio=0.85,  # Keep 85% of actual code for generation
                pattern_threshold=0.95,  # Very high threshold for patterns
                focus_areas=['class_definitions', 'method_implementations', 'logic_flow'],
                max_compression=2.0,  # Very light compression for generation
                preserve_implementations=True
            ),
            
            TaskType.DEBUG: CompressionMode(
                preserve_ratio=0.9,  # Keep 90% for debugging - need full context
                pattern_threshold=0.98,  # Almost never use patterns
                focus_areas=['error_handling', 'validation_logic', 'control_flow', 'logging'],
                max_compression=1.5,  # Minimal compression for debugging
                preserve_implementations=True
            ),
            
            TaskType.TROUBLESHOOT: CompressionMode(
                preserve_ratio=0.8,  # Keep 80% for troubleshooting
                pattern_threshold=0.9,
                focus_areas=['data_flow', 'state_changes', 'database_queries', 'api_calls'],
                max_compression=2.5,  # Light compression
                preserve_implementations=True
            ),
            
            TaskType.EXPLAIN: CompressionMode(
                preserve_ratio=0.6,  # Can compress more for explanation
                pattern_threshold=0.8,
                focus_areas=['docstrings', 'comments', 'function_signatures', 'class_hierarchy'],
                max_compression=5.0,  # Moderate compression for explain
                preserve_implementations=False  # Signatures often enough
            ),
            
            TaskType.COMBINE: CompressionMode(
                preserve_ratio=0.75,  # Balance between size and completeness
                pattern_threshold=0.85,
                focus_areas=['main_logic', 'public_apis', 'integration_points'],
                max_compression=3.0,  # Light compression for monoscript
                preserve_implementations=True  # Need working code
            ),
            
            TaskType.OPTIMIZE: CompressionMode(
                preserve_ratio=0.85,  # Keep most code to see performance issues
                pattern_threshold=0.9,
                focus_areas=['algorithms', 'loops', 'database_queries', 'cache_usage'],
                max_compression=2.0,  # Very light compression for optimization
                preserve_implementations=True
            )
        }
    
    def detect_task_intent(self, query: str) -> TaskType:
        """
        Intelligently detect what the user wants to do
        """
        query_lower = query.lower()
        
        # Check for specific task indicators
        if any(word in query_lower for word in ['combine', 'merge', 'monoscript', 'single file', 'unified']):
            return TaskType.COMBINE
            
        elif any(word in query_lower for word in ['debug', 'error', 'fix', 'broken', 'exception', 'crash']):
            return TaskType.DEBUG
            
        elif any(word in query_lower for word in ['explain', 'how', 'what', 'why', 'understand', 'does']):
            return TaskType.EXPLAIN
            
        elif any(word in query_lower for word in ['troubleshoot', 'issue', 'problem', 'wrong', 'not working']):
            return TaskType.TROUBLESHOOT
            
        elif any(word in query_lower for word in ['optimize', 'performance', 'slow', 'speed', 'faster', 'improve']):
            return TaskType.OPTIMIZE
            
        else:
            # Default to generation for create/build/implement queries
            return TaskType.GENERATE
    
    def get_compression_mode(self, task_type: TaskType) -> CompressionMode:
        """Get the compression configuration for a task type"""
        return self.compression_modes[task_type]
    
    def calculate_file_importance_for_task(self, filename: str, task_type: TaskType) -> float:
        """
        Calculate file importance based on task type
        """
        filename_lower = filename.lower()
        base_importance = 1.0
        
        if task_type == TaskType.DEBUG:
            # Debugging prioritizes error handling and tests
            if any(term in filename_lower for term in ['error', 'exception', 'log', 'debug']):
                base_importance *= 3.0
            elif 'test' in filename_lower:
                base_importance *= 2.5
            elif any(term in filename_lower for term in ['handler', 'validator']):
                base_importance *= 2.0
                
        elif task_type == TaskType.GENERATE:
            # Generation prioritizes templates and base classes
            if any(term in filename_lower for term in ['template', 'base', 'abstract', 'factory']):
                base_importance *= 2.5
            elif any(term in filename_lower for term in ['model', 'schema', 'interface']):
                base_importance *= 2.0
            elif 'example' in filename_lower:
                base_importance *= 1.5
                
        elif task_type == TaskType.EXPLAIN:
            # Explanation prioritizes docs and main entry points
            if any(term in filename_lower for term in ['readme', 'doc', 'guide']):
                base_importance *= 3.0
            elif any(term in filename_lower for term in ['main', 'app', 'index', '__init__']):
                base_importance *= 2.0
            elif 'example' in filename_lower:
                base_importance *= 1.8
                
        elif task_type == TaskType.TROUBLESHOOT:
            # Troubleshooting prioritizes the problem domain
            if any(term in filename_lower for term in ['service', 'manager', 'handler']):
                base_importance *= 2.0
            elif any(term in filename_lower for term in ['database', 'cache', 'queue']):
                base_importance *= 1.8
            elif 'config' in filename_lower:
                base_importance *= 1.5
                
        elif task_type == TaskType.COMBINE:
            # Combining prioritizes core functionality
            if any(term in filename_lower for term in ['main', 'core', 'app']):
                base_importance *= 2.5
            elif any(term in filename_lower for term in ['model', 'service', 'controller']):
                base_importance *= 2.0
            elif 'util' in filename_lower:
                base_importance *= 1.2
            elif 'test' in filename_lower:
                base_importance *= 0.3  # Tests less important for monoscript
                
        elif task_type == TaskType.OPTIMIZE:
            # Optimization prioritizes performance-critical code
            if any(term in filename_lower for term in ['algorithm', 'process', 'compute']):
                base_importance *= 2.5
            elif any(term in filename_lower for term in ['cache', 'pool', 'buffer']):
                base_importance *= 2.0
            elif 'database' in filename_lower:
                base_importance *= 1.8
        
        return base_importance
    
    def compress_with_implementation_preservation(
        self, 
        content: str, 
        target_size: int,
        mode: CompressionMode
    ) -> str:
        """
        Compress while preserving actual implementations based on mode
        """
        if len(content) <= target_size:
            return content
        
        try:
            # Try to parse as Python code
            tree = ast.parse(content)
            preserved_parts = []
            
            # Extract imports (always preserve)
            imports = self._extract_imports(tree)
            preserved_parts.extend(imports)
            
            # Extract and compress based on mode
            if mode.preserve_implementations:
                # Keep actual code
                classes = self._extract_classes_with_implementation(tree, mode)
                functions = self._extract_functions_with_implementation(tree, mode)
            else:
                # Just signatures for explanation
                classes = self._extract_class_signatures(tree)
                functions = self._extract_function_signatures(tree)
            
            preserved_parts.extend(classes)
            preserved_parts.extend(functions)
            
            result = '\n\n'.join(preserved_parts)
            
            # If still too large, apply smart truncation
            if len(result) > target_size:
                result = self._smart_truncate(result, target_size, mode)
            
            return result
            
        except SyntaxError:
            # Not valid Python, use text-based compression
            return self._text_based_compression(content, target_size, mode)
    
    def _extract_imports(self, tree: ast.AST) -> List[str]:
        """Extract all import statements"""
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(f"import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for alias in node.names:
                    imports.append(f"from {module} import {alias.name}")
        return imports[:20]  # Limit to 20 most important imports
    
    def _extract_classes_with_implementation(
        self, 
        tree: ast.AST, 
        mode: CompressionMode
    ) -> List[str]:
        """Extract classes with actual implementation"""
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_parts = [f"class {node.name}:"]
                
                # Add docstring if present
                docstring = ast.get_docstring(node)
                if docstring and 'docstrings' in mode.focus_areas:
                    class_parts.append(f'    """{docstring[:100]}..."""')
                
                # Add methods with implementation
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        method_str = self._compress_function(item, mode, indent="    ")
                        if method_str:
                            class_parts.append(method_str)
                
                # If no methods added, add pass
                if len(class_parts) == 1:
                    class_parts.append("    pass")
                
                classes.append('\n'.join(class_parts))
        
        return classes
    
    def _compress_function(
        self, 
        func_node: ast.FunctionDef,
        mode: CompressionMode,
        indent: str = ""
    ) -> str:
        """Compress a function while preserving key implementation"""
        result_parts = []
        
        # Function signature
        args = []
        for arg in func_node.args.args:
            args.append(arg.arg)
        signature = f"{indent}def {func_node.name}({', '.join(args)}):"
        result_parts.append(signature)
        
        if not mode.preserve_implementations:
            # Just add a placeholder
            result_parts.append(f"{indent}    pass")
            return '\n'.join(result_parts)
        
        # Add docstring if present
        docstring = ast.get_docstring(func_node)
        if docstring:
            result_parts.append(f'{indent}    """{docstring[:50]}..."""')
        
        # Preserve key implementation based on mode
        body_lines = []
        preserve_count = max(3, int(len(func_node.body) * mode.preserve_ratio))
        
        for i, stmt in enumerate(func_node.body[:preserve_count]):
            if isinstance(stmt, ast.Return):
                # Always keep return statements
                try:
                    body_lines.append(f"{indent}    return {ast.unparse(stmt.value)}")
                except:
                    body_lines.append(f"{indent}    return ...")
                    
            elif isinstance(stmt, ast.Assign):
                # Keep key assignments
                try:
                    body_lines.append(f"{indent}    {ast.unparse(stmt)}")
                except:
                    pass
                    
            elif isinstance(stmt, (ast.If, ast.For, ast.While)):
                # Keep control flow structure
                if isinstance(stmt, ast.If):
                    body_lines.append(f"{indent}    if ...:")
                elif isinstance(stmt, ast.For):
                    body_lines.append(f"{indent}    for ... in ...:")
                elif isinstance(stmt, ast.While):
                    body_lines.append(f"{indent}    while ...:")
                body_lines.append(f"{indent}        # implementation")
                
            elif isinstance(stmt, ast.Raise) and 'error_handling' in mode.focus_areas:
                # Keep error handling for debug mode
                body_lines.append(f"{indent}    raise ...")
        
        # Add indication if more code exists
        if len(func_node.body) > preserve_count:
            body_lines.append(f"{indent}    # ... {len(func_node.body) - preserve_count} more lines")
        
        # Ensure function has at least pass if empty
        if not body_lines:
            body_lines.append(f"{indent}    pass")
        
        result_parts.extend(body_lines)
        return '\n'.join(result_parts)
    
    def _extract_functions_with_implementation(
        self,
        tree: ast.AST,
        mode: CompressionMode
    ) -> List[str]:
        """Extract standalone functions with implementation"""
        functions = []
        
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                func_str = self._compress_function(node, mode)
                if func_str:
                    functions.append(func_str)
        
        return functions
    
    def _extract_class_signatures(self, tree: ast.AST) -> List[str]:
        """Extract just class signatures for explanation"""
        signatures = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                methods = []
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        methods.append(item.name)
                
                sig = f"class {node.name}:  # Methods: {', '.join(methods[:5])}"
                signatures.append(sig)
        
        return signatures
    
    def _extract_function_signatures(self, tree: ast.AST) -> List[str]:
        """Extract just function signatures"""
        signatures = []
        
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                args = [arg.arg for arg in node.args.args]
                sig = f"def {node.name}({', '.join(args)}): ..."
                signatures.append(sig)
        
        return signatures
    
    def _text_based_compression(
        self,
        content: str,
        target_size: int,
        mode: CompressionMode
    ) -> str:
        """Fallback text-based compression for non-Python files"""
        lines = content.split('\n')
        keep_lines = int(len(lines) * mode.preserve_ratio)
        
        # Keep first and last portions
        if keep_lines > 20:
            result = lines[:keep_lines//2] + ['...'] + lines[-keep_lines//2:]
        else:
            result = lines[:keep_lines]
        
        compressed = '\n'.join(result)
        
        if len(compressed) > target_size:
            compressed = compressed[:target_size-4] + '...'
        
        return compressed
    
    def _smart_truncate(self, content: str, target_size: int, mode: CompressionMode) -> str:
        """Smart truncation that preserves structure"""
        if len(content) <= target_size:
            return content
        
        # Try to truncate at logical boundaries
        lines = content.split('\n')
        result = []
        current_size = 0
        
        for line in lines:
            if current_size + len(line) > target_size - 100:  # Leave buffer
                result.append("# ... truncated for space ...")
                break
            result.append(line)
            current_size += len(line) + 1
        
        return '\n'.join(result)

# Export the main class
__all__ = ['TaskAwareCompressionSystem', 'TaskType', 'CompressionMode']
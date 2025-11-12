#!/usr/bin/env python3
"""
Task-Aware Compression Fix for HydraCompress
Different compression strategies for different tasks
"""

import os
from typing import Dict, List, Tuple
from collections import Counter

class TaskAwareCompressionFix:
    """
    Different compression strategies for different tasks
    """
    
    def __init__(self):
        self.task_configs = {
            'generate': {
                'max_compression': 5.0,  # Reduced from 8x for better code visibility
                'preserve_implementations': True,
                'expand_patterns': True,
                'min_code_visibility': 0.8,
                'pattern_threshold': 5,  # Only pattern if repeated 5+ times
                'min_pattern_length': 20  # Don't pattern short lines
            },
            'debug': {
                'max_compression': 4.0,  # Even less compression for debugging
                'preserve_implementations': True,
                'expand_patterns': True,
                'min_code_visibility': 0.9,
                'pattern_threshold': 7,
                'min_pattern_length': 25
            },
            'analyze': {
                'max_compression': 10.0,
                'preserve_implementations': False,
                'expand_patterns': False,
                'min_code_visibility': 0.3,
                'pattern_threshold': 3,
                'min_pattern_length': 15
            },
            'store': {
                'max_compression': 50.0,
                'preserve_implementations': False,
                'expand_patterns': False,
                'min_code_visibility': 0.1,
                'pattern_threshold': 2,
                'min_pattern_length': 10
            }
        }
    
    def compress_for_task(self, content: str, task: str = 'generate') -> tuple:
        """
        Apply task-specific compression
        """
        config = self.task_configs.get(task, self.task_configs['generate'])
        
        # Step 1: Extract patterns with limits
        patterns = self.extract_patterns_with_limits(
            content, 
            max_compression=config['max_compression'],
            min_frequency=config['pattern_threshold'],
            min_length=config['min_pattern_length']
        )
        
        # Step 2: Apply patterns selectively
        compressed = self.apply_patterns_selectively(
            content, 
            patterns,
            preserve_ratio=config['min_code_visibility']
        )
        
        # Step 3: Expand if needed for generation
        if config['expand_patterns']:
            from .pattern_deduplication_fix import PatternExpansionForGeneration
            expander = PatternExpansionForGeneration()
            compressed = expander.prepare_for_generation(compressed, patterns, task)
        
        return compressed, patterns
    
    def extract_patterns_with_limits(self, content: str, 
                                    max_compression: float,
                                    min_frequency: int = 3,
                                    min_length: int = 15) -> dict:
        """
        Extract patterns but limit compression ratio
        """
        patterns = {}
        lines = content.split('\n')
        line_counts = Counter(lines)
        
        # Filter lines that should not be patterned
        avoid_patterns = [
            '"""', "'''",  # Docstring delimiters
            '{', '}', '[', ']', '(', ')',  # Brackets
            'try:', 'except:', 'else:', 'finally:',  # Control flow
            'pass', 'continue', 'break', 'return'  # Simple statements
        ]
        
        pattern_id_counter = 0
        
        for line, count in line_counts.items():
            # Skip empty lines and whitespace
            if not line.strip():
                continue
            
            # Skip lines we should avoid patterning
            if line.strip() in avoid_patterns:
                continue
            
            # Check if line meets criteria
            if count >= min_frequency and len(line) >= min_length:
                # Calculate if this would exceed max compression
                compression_ratio = count
                
                if compression_ratio <= max_compression:
                    # Don't pattern critical code structures for generation
                    if any(kw in line for kw in ['def ', 'class ', '__init__', '__main__']):
                        if count < min_frequency * 2:  # Higher threshold for critical code
                            continue
                    
                    pattern_id = f"@P{pattern_id_counter}"
                    patterns[line] = pattern_id
                    pattern_id_counter += 1
        
        return patterns
    
    def apply_patterns_selectively(self, content: str, patterns: dict, 
                                  preserve_ratio: float = 0.7) -> str:
        """
        Apply patterns while preserving code visibility
        """
        if not patterns:
            return content
        
        lines = content.split('\n')
        result = []
        patterns_applied = 0
        total_candidates = 0
        
        for line in lines:
            if line in patterns:
                total_candidates += 1
                
                # Decide whether to apply pattern based on preserve_ratio
                # For critical code, tend to keep it expanded
                if any(kw in line for kw in ['def ', 'class ', 'return ', 'import ']):
                    # Higher chance to keep critical code visible
                    if patterns_applied / max(1, total_candidates) < (1 - preserve_ratio):
                        result.append(patterns[line])
                        patterns_applied += 1
                    else:
                        result.append(line)
                else:
                    # Regular code - use standard ratio
                    if patterns_applied / max(1, total_candidates) < (1 - preserve_ratio * 0.5):
                        result.append(patterns[line])
                        patterns_applied += 1
                    else:
                        result.append(line)
            else:
                result.append(line)
        
        return '\n'.join(result)


class FileContentHandlerFix:
    """
    Ensure actual file content is provided, not references
    """
    
    def __init__(self):
        self.loaded_files = {}
        
    def load_and_prepare_files(self, file_paths: list) -> dict:
        """
        Load actual file content and prepare for compression
        """
        # Step 1: Deduplicate file list
        unique_files = []
        seen = set()
        
        for filepath in file_paths:
            # Normalize the path
            normalized = os.path.normpath(filepath)
            if normalized not in seen:
                unique_files.append(normalized)
                seen.add(normalized)
        
        # Step 2: Load actual content
        file_contents = {}
        
        for filepath in unique_files:
            try:
                # Try different path variations
                possible_paths = [
                    filepath,
                    f"{filepath}.py" if not filepath.endswith('.py') else filepath,
                    os.path.join('core', os.path.basename(filepath)),
                    os.path.join('storage', os.path.basename(filepath))
                ]
                
                content = None
                for path in possible_paths:
                    if os.path.exists(path):
                        with open(path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            break
                
                if content:
                    # Store with normalized name
                    normalized_name = os.path.basename(filepath)
                    if not normalized_name.endswith('.py'):
                        normalized_name += '.py'
                    file_contents[normalized_name] = content
                else:
                    print(f"Warning: Could not find {filepath}")
                    
            except Exception as e:
                print(f"Error loading {filepath}: {e}")
                continue
        
        self.loaded_files = file_contents
        return file_contents
    
    def prepare_monoscript_content(self, file_contents: dict, 
                                  task: str = 'generate') -> str:
        """
        Prepare content for monoscript generation with actual code
        """
        # Identify file categories
        critical_files = self.identify_critical_files(file_contents)
        
        # Build monoscript with actual code
        monoscript_parts = []
        
        # Add header
        monoscript_parts.append("#!/usr/bin/env python3")
        monoscript_parts.append('"""')
        monoscript_parts.append("HydraCompress Combined Monoscript")
        monoscript_parts.append(f"Task: {task.upper()}")
        monoscript_parts.append(f"Files: {len(file_contents)}")
        monoscript_parts.append('"""')
        monoscript_parts.append("")
        
        # Add imports first (deduplicated)
        imports = self.collect_imports(file_contents)
        if imports:
            monoscript_parts.append("# ===== IMPORTS =====")
            monoscript_parts.append(imports)
            monoscript_parts.append("")
        
        # Add critical files with minimal compression
        if critical_files:
            monoscript_parts.append("# ===== CRITICAL FILES =====")
            for filename in critical_files:
                if filename in file_contents:
                    content = file_contents[filename]
                    # Light compression for critical files
                    compressed = self.light_compress(content, task)
                    monoscript_parts.append(f"\n# ===== {filename} =====")
                    monoscript_parts.append(compressed)
        
        # Add supporting files with moderate compression
        supporting_files = [f for f in file_contents if f not in critical_files]
        if supporting_files:
            monoscript_parts.append("\n# ===== SUPPORTING FILES =====")
            for filename in supporting_files[:50]:  # Limit to 50 supporting files
                content = file_contents[filename]
                compressed = self.moderate_compress(content, task)
                monoscript_parts.append(f"\n# ===== {filename} =====")
                monoscript_parts.append(compressed)
        
        return '\n'.join(monoscript_parts)
    
    def identify_critical_files(self, file_contents: dict) -> list:
        """
        Identify which files are critical for the monoscript
        """
        critical = []
        scores = {}
        
        for filename, content in file_contents.items():
            score = 0
            
            # Filename indicators
            if any(indicator in filename.lower() for indicator in [
                'main', 'hydracompress', 'core', 'engine', 
                'context', 'compress', 'pipeline', 'framework'
            ]):
                score += 10
            
            # Content indicators
            if '__main__' in content:
                score += 20
            if 'class HydraCompress' in content:
                score += 15
            if 'def amplify_context' in content:
                score += 10
            
            # Size indicator (larger files often more important)
            score += min(10, len(content) / 1000)
            
            scores[filename] = score
        
        # Sort by score and return top 25
        sorted_files = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [f[0] for f in sorted_files[:25]]
    
    def collect_imports(self, file_contents: dict) -> str:
        """
        Collect and deduplicate imports from all files
        """
        all_imports = set()
        
        for content in file_contents.values():
            lines = content.split('\n')
            for line in lines[:50]:  # Check first 50 lines
                if line.strip().startswith(('import ', 'from ')):
                    all_imports.add(line.strip())
        
        # Organize imports
        stdlib = []
        third_party = []
        local = []
        
        stdlib_modules = {
            'os', 'sys', 'json', 'time', 're', 'hashlib', 'pathlib',
            'typing', 'dataclasses', 'collections', 'itertools', 'functools',
            'asyncio', 'threading', 'subprocess', 'datetime', 'math', 'random'
        }
        
        for imp in sorted(all_imports):
            if any(mod in imp for mod in stdlib_modules):
                stdlib.append(imp)
            elif 'from .' in imp or 'from core' in imp:
                local.append(imp)
            else:
                third_party.append(imp)
        
        result = []
        if stdlib:
            result.append("# Standard library")
            result.extend(stdlib)
        if third_party:
            result.append("\n# Third-party")
            result.extend(third_party)
        if local:
            result.append("\n# Local imports")
            result.extend(local)
        
        return '\n'.join(result)
    
    def light_compress(self, content: str, task: str = 'generate') -> str:
        """
        Light compression for critical files - preserve most code
        """
        lines = content.split('\n')
        result = []
        
        for line in lines:
            # Skip empty lines and pure whitespace
            if not line.strip():
                continue
            # Skip repetitive comments
            if line.strip().startswith('#') and len(line.strip()) < 10:
                continue
            # Keep everything else
            result.append(line)
        
        return '\n'.join(result)
    
    def moderate_compress(self, content: str, task: str = 'generate') -> str:
        """
        Moderate compression for supporting files
        """
        lines = content.split('\n')
        result = []
        in_docstring = False
        
        for line in lines:
            # Toggle docstring state
            if '"""' in line or "'''" in line:
                in_docstring = not in_docstring
                if not in_docstring:
                    result.append(line)  # Keep closing docstring
                continue
            
            # Skip docstring content
            if in_docstring:
                continue
            
            # Skip empty lines
            if not line.strip():
                continue
            
            # Keep code lines
            result.append(line)
        
        return '\n'.join(result)
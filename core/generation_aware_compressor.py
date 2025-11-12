#!/usr/bin/env python3
"""
Generation-Aware Compressor for HydraCompress
Provides appropriate compression levels based on task type
GENERATE needs much more detail than ANALYZE or OVERVIEW
"""

import re
import ast
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from pathlib import Path

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.atomic_meta_sampler import AtomicMetaSampler


@dataclass
class TaskCompressionConfig:
    """Configuration for task-specific compression"""
    task_type: str
    max_compression: float
    min_chars_critical: int
    min_chars_support: int
    min_chars_reference: int
    preserve_implementation: bool
    expand_patterns: bool
    

class GenerationAwareCompressor:
    """
    Smart compressor that adjusts compression based on task requirements
    """
    
    def __init__(self):
        # Task-specific configurations
        self.task_configs = {
            'generate': TaskCompressionConfig(
                task_type='generate',
                max_compression=15.0,  # Max 15x for generation
                min_chars_critical=2000,  # Critical files need lots of detail
                min_chars_support=1000,   # Supporting files need some detail
                min_chars_reference=500,   # Even reference files need substance
                preserve_implementation=True,
                expand_patterns=True  # MUST expand for generation
            ),
            'analyze': TaskCompressionConfig(
                task_type='analyze',
                max_compression=25.0,
                min_chars_critical=1000,
                min_chars_support=500,
                min_chars_reference=300,
                preserve_implementation=False,
                expand_patterns=False
            ),
            'debug': TaskCompressionConfig(
                task_type='debug',
                max_compression=20.0,
                min_chars_critical=1500,
                min_chars_support=800,
                min_chars_reference=400,
                preserve_implementation=True,
                expand_patterns=True
            ),
            'overview': TaskCompressionConfig(
                task_type='overview',
                max_compression=50.0,
                min_chars_critical=500,
                min_chars_support=300,
                min_chars_reference=100,
                preserve_implementation=False,
                expand_patterns=False
            )
        }
        
        self.atomic_sampler = AtomicMetaSampler()
        
    def compress_for_task(self, 
                         files: Dict[str, str],
                         task_type: str = 'generate',
                         target_tokens: int = 32000) -> Dict:
        """
        Compress files appropriately for the task
        
        Args:
            files: Dict of filename -> content
            task_type: Type of task (generate, analyze, debug, overview)
            target_tokens: Target token budget
            
        Returns:
            Compression result with appropriate detail level
        """
        # Get task configuration
        config = self.task_configs.get(task_type, self.task_configs['generate'])
        
        print(f"\n🎯 Task-Aware Compression for {task_type.upper()}")
        print("=" * 60)
        print(f"Files: {len(files)}")
        print(f"Target: {target_tokens} tokens")
        print(f"Max compression: {config.max_compression}x")
        print(f"Min chars (critical/support/ref): {config.min_chars_critical}/{config.min_chars_support}/{config.min_chars_reference}")
        
        # Categorize files by importance
        categorized = self._categorize_files(files)
        
        # Calculate budget distribution
        char_budget = target_tokens * 4  # Approximate chars from tokens
        distribution = self._calculate_distribution(
            categorized, 
            char_budget,
            config
        )
        
        # Compress each category appropriately
        compressed_files = {}
        all_patterns = {}
        
        for category, file_list in categorized.items():
            category_budget = distribution[category]
            files_in_category = len(file_list)
            
            if files_in_category == 0:
                continue
                
            chars_per_file = category_budget // files_in_category
            
            # Ensure minimum sizes
            if category == 'critical':
                chars_per_file = max(chars_per_file, config.min_chars_critical)
            elif category == 'supporting':
                chars_per_file = max(chars_per_file, config.min_chars_support)
            else:
                chars_per_file = max(chars_per_file, config.min_chars_reference)
            
            print(f"\n📁 {category.upper()} files ({files_in_category}):")
            print(f"   Budget per file: {chars_per_file} chars")
            
            for filename in file_list:
                content = files[filename]
                original_size = len(content)
                
                # Calculate preservation ratio
                target_ratio = min(1.0, chars_per_file / original_size)
                
                # For generation, ensure minimum preservation
                if task_type == 'generate':
                    target_ratio = max(target_ratio, 1.0 / config.max_compression)
                
                # Compress the file
                if config.preserve_implementation:
                    compressed, patterns = self._compress_with_implementation(
                        content, 
                        target_ratio,
                        chars_per_file
                    )
                else:
                    compressed, patterns = self.atomic_sampler.meta_sample(
                        content,
                        target_ratio
                    )
                
                compressed_files[filename] = compressed
                all_patterns.update(patterns)
                
                compression_ratio = original_size / max(1, len(compressed))
                print(f"   {filename}: {original_size} → {len(compressed)} ({compression_ratio:.1f}x)")
        
        # Combine all files
        combined = self._combine_files(compressed_files, all_patterns, config)
        
        # Calculate final stats
        original_total = sum(len(c) for c in files.values())
        compressed_total = len(combined)
        final_ratio = original_total / max(1, compressed_total)
        final_tokens = compressed_total // 4
        
        print(f"\n📊 Final Results:")
        print(f"   Original: {original_total:,} chars")
        print(f"   Compressed: {compressed_total:,} chars")
        print(f"   Ratio: {final_ratio:.1f}x")
        print(f"   Tokens: {final_tokens:,} / {target_tokens:,}")
        print(f"   Patterns: {len(all_patterns)}")
        
        # Verify compression limits
        if final_ratio > config.max_compression:
            print(f"   ⚠️ Warning: Compression {final_ratio:.1f}x exceeds limit {config.max_compression}x")
            print(f"   → Files may need less aggressive compression for {task_type}")
        
        return {
            'content': combined,
            'size': compressed_total,
            'tokens': final_tokens,
            'compression_ratio': final_ratio,
            'patterns': all_patterns,
            'task_type': task_type,
            'within_limits': final_ratio <= config.max_compression
        }
    
    def _categorize_files(self, files: Dict[str, str]) -> Dict[str, List[str]]:
        """Categorize files by importance"""
        critical = []
        supporting = []
        reference = []
        
        for filename, content in files.items():
            lower_name = filename.lower()
            
            # Critical files (need most detail)
            if any(pattern in lower_name for pattern in [
                'main', 'app', 'core', 'engine', 'compress', 
                'generate', 'model', 'pipeline', 'config'
            ]):
                critical.append(filename)
            # Supporting files (need some detail)
            elif any(pattern in lower_name for pattern in [
                'util', 'helper', 'service', 'manager', 
                'handler', 'processor', 'controller'
            ]):
                supporting.append(filename)
            # Test files are critical for generation
            elif 'test' in lower_name and not 'test_' in lower_name:
                critical.append(filename)
            # Reference files (minimal detail)
            else:
                reference.append(filename)
        
        return {
            'critical': critical,
            'supporting': supporting,
            'reference': reference
        }
    
    def _calculate_distribution(self, 
                              categorized: Dict[str, List[str]], 
                              char_budget: int,
                              config: TaskCompressionConfig) -> Dict[str, int]:
        """Calculate character budget distribution"""
        counts = {
            'critical': len(categorized['critical']),
            'supporting': len(categorized['supporting']),
            'reference': len(categorized['reference'])
        }
        
        total_files = sum(counts.values())
        
        if total_files == 0:
            return {'critical': 0, 'supporting': 0, 'reference': 0}
        
        # For generation, give more budget to critical files
        if config.task_type == 'generate':
            distribution = {
                'critical': int(char_budget * 0.5),    # 50% for critical
                'supporting': int(char_budget * 0.35),  # 35% for supporting
                'reference': int(char_budget * 0.15)    # 15% for reference
            }
        else:
            # More even distribution for other tasks
            distribution = {
                'critical': int(char_budget * 0.4),
                'supporting': int(char_budget * 0.35),
                'reference': int(char_budget * 0.25)
            }
        
        # Adjust for file counts
        for category in ['critical', 'supporting', 'reference']:
            if counts[category] == 0:
                # Redistribute budget
                budget_to_redistribute = distribution[category]
                distribution[category] = 0
                
                # Give to other categories proportionally
                other_categories = [c for c in counts if c != category and counts[c] > 0]
                if other_categories:
                    per_category = budget_to_redistribute // len(other_categories)
                    for other_cat in other_categories:
                        distribution[other_cat] += per_category
        
        return distribution
    
    def _compress_with_implementation(self, 
                                     content: str, 
                                     target_ratio: float,
                                     min_chars: int) -> Tuple[str, Dict]:
        """Compress while preserving implementation details"""
        # Parse the code
        try:
            tree = ast.parse(content)
        except:
            # Fallback to line-based preservation
            return self._compress_with_lines(content, target_ratio, min_chars)
        
        preserved = []
        patterns = {}
        
        # Always include imports
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                import_str = ast.get_source_segment(content, node)
                if import_str:
                    preserved.append(import_str)
        
        # Include class definitions with key methods
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_str = f"class {node.name}"
                if node.bases:
                    bases = ', '.join([ast.get_source_segment(content, b) or 'object' 
                                      for b in node.bases])
                    class_str += f"({bases})"
                class_str += ":"
                preserved.append(class_str)
                
                # Include __init__ and at least one other method with body
                method_count = 0
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        method_str = ast.get_source_segment(content, item)
                        if not method_str:
                            continue
                        
                        # Always include __init__
                        if item.name == '__init__':
                            preserved.append(self._indent(method_str))
                            method_count += 1
                        # Include first 2 other methods with implementation
                        elif method_count < 3 and len(method_str) > 50:
                            # Include actual implementation
                            preserved.append(self._indent(method_str))
                            method_count += 1
                        else:
                            # Just signature for others
                            sig = self._get_signature(item, content)
                            preserved.append(f"    {sig}")
                            preserved.append("        pass")
        
        # Include main functions
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                if node.name in ['main', 'run', 'process', 'execute']:
                    func_str = ast.get_source_segment(content, node)
                    if func_str:
                        preserved.append(func_str)
        
        result = '\n'.join(preserved)
        
        # Ensure minimum size
        if len(result) < min_chars:
            # Add more content
            lines = content.split('\n')
            for line in lines:
                if len(result) >= min_chars:
                    break
                if line.strip() and line not in result:
                    result += '\n' + line
        
        return result, patterns
    
    def _compress_with_lines(self, content: str, target_ratio: float, min_chars: int) -> Tuple[str, Dict]:
        """Simple line-based compression"""
        lines = content.split('\n')
        target_lines = max(10, int(len(lines) * target_ratio))
        target_chars = max(min_chars, int(len(content) * target_ratio))
        
        preserved = []
        current_size = 0
        
        # Priority patterns
        priority_patterns = [
            r'^import ', r'^from ', r'^class ', r'^def ',
            r'^\s+def __init__', r'^\s+def main', r'^\s+def run',
            r'return ', r'yield ', r'raise '
        ]
        
        # First pass: high priority lines
        for line in lines:
            if current_size >= target_chars:
                break
            if any(re.match(p, line) for p in priority_patterns):
                preserved.append(line)
                current_size += len(line) + 1
        
        # Second pass: fill to target
        for line in lines:
            if current_size >= target_chars:
                break
            if line not in preserved and line.strip():
                preserved.append(line)
                current_size += len(line) + 1
        
        return '\n'.join(preserved), {}
    
    def _combine_files(self, 
                      files: Dict[str, str], 
                      patterns: Dict,
                      config: TaskCompressionConfig) -> str:
        """Combine compressed files with appropriate formatting"""
        result = []
        
        # Add header
        result.append(f"# TASK-AWARE COMPRESSION FOR {config.task_type.upper()}")
        result.append(f"# Files: {len(files)}")
        result.append(f"# Max compression: {config.max_compression}x")
        
        # Expand patterns if needed for generation
        if config.expand_patterns and patterns:
            result.append("\n# PATTERN EXPANSIONS:")
            for pattern_id, pattern_data in list(patterns.items())[:10]:  # First 10
                if isinstance(pattern_data, dict):
                    result.append(f"# {pattern_id}: {pattern_data.get('description', 'pattern')}")
                    if 'content' in pattern_data:
                        # Include first 3 lines as example
                        lines = pattern_data['content'].split('\n')[:3]
                        for line in lines:
                            result.append(f"#   {line}")
        
        result.append("\n# BEGIN CODE:")
        result.append("=" * 60)
        
        # Add files
        for filename, content in files.items():
            result.append(f"\n# {filename}")
            result.append(content)
            result.append("")
        
        return '\n'.join(result)
    
    def _indent(self, text: str, spaces: int = 4) -> str:
        """Indent text by specified spaces"""
        lines = text.split('\n')
        return '\n'.join(' ' * spaces + line if line.strip() else '' 
                        for line in lines)
    
    def _get_signature(self, node: ast.FunctionDef, content: str) -> str:
        """Get function signature"""
        try:
            lines = content.split('\n')
            start_line = lines[node.lineno - 1].strip()
            
            if not start_line.endswith(':'):
                # Multi-line signature
                sig_lines = [start_line]
                for i in range(node.lineno, min(node.lineno + 5, len(lines))):
                    line = lines[i].strip()
                    sig_lines.append(line)
                    if ':' in line:
                        break
                return ' '.join(sig_lines)
            
            return start_line
        except:
            return f"def {node.name}():"


def test_generation_aware():
    """Test generation-aware compression"""
    
    # Create test files
    test_files = {}
    
    # Critical file with important logic
    test_files['main.py'] = """
import os
import sys
from typing import Dict, List

class MainApplication:
    def __init__(self):
        self.config = self.load_config()
        self.modules = []
        self.results = {}
    
    def load_config(self) -> Dict:
        config_path = os.environ.get('CONFIG_PATH', './config.json')
        if os.path.exists(config_path):
            with open(config_path) as f:
                return json.load(f)
        return {'mode': 'default'}
    
    def process(self, data: List) -> Dict:
        results = {}
        for item in data:
            processed = self.transform(item)
            validated = self.validate(processed)
            if validated:
                results[item.id] = processed
        return results
    
    def transform(self, item):
        # Complex transformation logic
        return item.apply_transforms()
    
    def validate(self, item):
        return item.is_valid()

def main():
    app = MainApplication()
    data = load_data()
    results = app.process(data)
    save_results(results)
""" * 3  # Make it bigger
    
    # Add more test files
    for i in range(10):
        test_files[f'module_{i}.py'] = f"""
class Module{i}:
    def __init__(self):
        self.id = {i}
    
    def process(self):
        return self.id * 2
""" * 5
    
    compressor = GenerationAwareCompressor()
    
    # Test different task types
    for task_type in ['generate', 'analyze', 'overview']:
        print(f"\n{'=' * 70}")
        print(f"Testing {task_type.upper()} compression")
        print('=' * 70)
        
        result = compressor.compress_for_task(
            test_files,
            task_type=task_type,
            target_tokens=8000
        )
        
        print(f"\n✅ Compression appropriate for {task_type}: {result['within_limits']}")
        
        # Show sample of output
        print(f"\nSample output (first 500 chars):")
        print("-" * 40)
        print(result['content'][:500])
        print("-" * 40)


if __name__ == "__main__":
    test_generation_aware()
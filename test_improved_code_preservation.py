#!/usr/bin/env python3
"""
Test the improved code preservation system that should give LLMs actual implementations
instead of generic patterns
"""

import asyncio
import sys
import os
import re

# Add current directory to Python path
sys.path.insert(0, os.getcwd())

async def test_realistic_code_preservation():
    """Test with realistic files that should produce combinable code for LLMs"""
    
    # Create realistic code files that an LLM should be able to combine
    test_files = {}
    
    # Core compression engine - should get high importance and preserve most code
    test_files['hydracompress_engine.py'] = '''#!/usr/bin/env python3
"""
HydraCompress core engine - main compression system
"""

import asyncio
import re
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

@dataclass
class CompressionResult:
    """Result of compression operation"""
    original_size: int
    compressed_size: int
    compression_ratio: float
    preserved_functions: int
    preserved_classes: int

class HydraCompressEngine:
    """
    Main compression engine that intelligently compresses code while preserving structure
    """
    
    def __init__(self, max_compression: float = 50.0):
        self.max_compression_ratio = max_compression
        self.pattern_dictionary = {}
        self.preserved_elements = {
            'functions': [],
            'classes': [],
            'imports': []
        }
    
    async def compress_codebase(self, files: Dict[str, str], target_tokens: int = 7500) -> CompressionResult:
        """
        Compress entire codebase while preserving essential functionality
        """
        total_original = sum(len(content) for content in files.values())
        target_chars = target_tokens * 4  # Approximate token-to-char conversion
        
        print(f"Compressing {len(files)} files from {total_original:,} chars to ~{target_chars:,} chars")
        
        compressed_files = {}
        total_functions = 0
        total_classes = 0
        
        for filename, content in files.items():
            # Calculate target size for this file based on its importance
            importance = self.calculate_file_importance(filename, content)
            file_target = max(100, int((len(content) / total_original) * target_chars * importance))
            
            compressed = await self.compress_single_file(content, file_target)
            compressed_files[filename] = compressed
            
            # Count preserved elements
            total_functions += len(re.findall(r'def\s+\w+\(', compressed))
            total_classes += len(re.findall(r'class\s+\w+', compressed))
        
        final_size = sum(len(content) for content in compressed_files.values())
        compression_ratio = total_original / final_size if final_size > 0 else 1.0
        
        return CompressionResult(
            original_size=total_original,
            compressed_size=final_size,
            compression_ratio=compression_ratio,
            preserved_functions=total_functions,
            preserved_classes=total_classes
        )
    
    async def compress_single_file(self, content: str, target_size: int) -> str:
        """
        Compress a single file while preserving actual implementations
        """
        if len(content) <= target_size:
            return content
        
        # Extract code structure
        code_elements = self.extract_code_elements(content)
        
        # Build compressed version preserving actual code
        compressed_parts = []
        
        # Always preserve imports
        for imp in code_elements['imports']:
            compressed_parts.append(imp)
        
        if code_elements['imports']:
            compressed_parts.append('')  # Blank line after imports
        
        current_size = sum(len(part) + 1 for part in compressed_parts)
        
        # Preserve classes with actual method implementations
        for class_def in code_elements['classes']:
            class_content = self.compress_class_with_implementations(class_def, target_size - current_size)
            if class_content and current_size + len(class_content) < target_size:
                compressed_parts.append(class_content)
                compressed_parts.append('')  # Blank line after class
                current_size += len(class_content) + 2
        
        # Preserve standalone functions with implementations
        for func_def in code_elements['functions']:
            func_content = self.compress_function_with_implementation(func_def, target_size - current_size)
            if func_content and current_size + len(func_content) < target_size:
                compressed_parts.append(func_content)
                compressed_parts.append('')  # Blank line after function
                current_size += len(func_content) + 2
        
        return '\n'.join(compressed_parts)
    
    def calculate_file_importance(self, filename: str, content: str) -> float:
        """Calculate importance factor for file allocation"""
        importance = 1.0
        filename_lower = filename.lower()
        
        # Core files get higher importance
        if any(core in filename_lower for core in ['engine', 'core', 'main', 'compress']):
            importance = 2.5
        elif any(important in filename_lower for important in ['manager', 'handler', 'processor']):
            importance = 2.0
        elif any(util in filename_lower for util in ['util', 'helper', 'config']):
            importance = 1.5
        elif any(low in filename_lower for low in ['test', '__init__', 'example']):
            importance = 0.5
        
        # Size-based adjustment
        if len(content) > 5000:
            importance *= 1.2
        elif len(content) < 500:
            importance *= 0.8
        
        return max(0.3, min(importance, 3.0))
    
    def extract_code_elements(self, content: str) -> Dict[str, List]:
        """Extract code elements with their full context"""
        elements = {
            'imports': [],
            'classes': [],
            'functions': []
        }
        
        lines = content.split('\n')
        i = 0
        
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            
            # Collect imports
            if stripped.startswith(('import ', 'from ')):
                elements['imports'].append(line)
                i += 1
                continue
            
            # Collect class definitions with their methods
            if stripped.startswith('class ') and ':' in stripped:
                class_def = self.extract_class_definition(lines, i)
                if class_def:
                    elements['classes'].append(class_def)
                    i = class_def['end_line']
                else:
                    i += 1
                continue
            
            # Collect function definitions
            if stripped.startswith(('def ', 'async def ')):
                func_def = self.extract_function_definition(lines, i)
                if func_def:
                    elements['functions'].append(func_def)
                    i = func_def['end_line']
                else:
                    i += 1
                continue
            
            i += 1
        
        return elements
    
    def extract_class_definition(self, lines: List[str], start_idx: int) -> Optional[Dict]:
        """Extract complete class definition with methods"""
        if start_idx >= len(lines):
            return None
        
        class_line = lines[start_idx]
        base_indent = len(class_line) - len(class_line.lstrip())
        
        class_def = {
            'signature': class_line,
            'methods': [],
            'full_content': [class_line],
            'start_line': start_idx,
            'end_line': start_idx + 1
        }
        
        i = start_idx + 1
        while i < len(lines):
            line = lines[i]
            current_indent = len(line) - len(line.lstrip())
            
            # If we're back to the same or lower indentation and the line has content
            if line.strip() and current_indent <= base_indent:
                break
            
            class_def['full_content'].append(line)
            
            # Check if this is a method definition
            if line.strip().startswith(('def ', 'async def ')):
                method_def = self.extract_function_definition(lines, i, in_class=True)
                if method_def:
                    class_def['methods'].append(method_def)
                    i = method_def['end_line']
                    continue
            
            i += 1
        
        class_def['end_line'] = i
        return class_def
    
    def extract_function_definition(self, lines: List[str], start_idx: int, in_class: bool = False) -> Optional[Dict]:
        """Extract complete function definition with body"""
        if start_idx >= len(lines):
            return None
        
        func_line = lines[start_idx]
        base_indent = len(func_line) - len(func_line.lstrip())
        
        func_def = {
            'signature': func_line,
            'body': [],
            'full_content': [func_line],
            'start_line': start_idx,
            'end_line': start_idx + 1,
            'in_class': in_class
        }
        
        i = start_idx + 1
        while i < len(lines):
            line = lines[i]
            current_indent = len(line) - len(line.lstrip())
            
            # If we're back to the same or lower indentation and the line has content
            if line.strip() and current_indent <= base_indent:
                break
            
            func_def['full_content'].append(line)
            func_def['body'].append(line)
            i += 1
        
        func_def['end_line'] = i
        return func_def
    
    def compress_class_with_implementations(self, class_def: Dict, max_size: int) -> str:
        """Compress class while preserving method implementations"""
        if max_size < 100:
            return ""
        
        result_lines = [class_def['signature']]
        
        # Add class docstring if present
        for line in class_def['full_content'][1:3]:
            stripped = line.strip()
            if stripped.startswith('"""') or stripped.startswith('\'\'\''):
                result_lines.append(line)
        
        current_size = sum(len(line) + 1 for line in result_lines)
        
        # Add method implementations
        for method in class_def['methods']:
            method_content = self.compress_function_with_implementation(method, max_size - current_size)
            if method_content and current_size + len(method_content) < max_size:
                # Indent properly for class context
                method_lines = method_content.split('\n')
                indented_lines = []
                for line in method_lines:
                    if line.strip():
                        indented_lines.append('    ' + line if not line.startswith('    ') else line)
                    else:
                        indented_lines.append('')
                
                result_lines.extend(indented_lines)
                result_lines.append('')  # Blank line between methods
                current_size += len(method_content) + 2
        
        return '\n'.join(result_lines)
    
    def compress_function_with_implementation(self, func_def: Dict, max_size: int) -> str:
        """Compress function while preserving actual implementation"""
        if max_size < 50:
            return ""
        
        result_lines = [func_def['signature']]
        
        # Add function docstring if present
        for line in func_def['body'][:3]:
            stripped = line.strip()
            if stripped.startswith('"""') or stripped.startswith('\'\'\''):
                result_lines.append(line)
        
        current_size = sum(len(line) + 1 for line in result_lines)
        
        # Add the most important lines of implementation
        important_body_lines = self.select_important_function_lines(func_def['body'])
        
        for line in important_body_lines:
            if current_size + len(line) + 1 > max_size:
                result_lines.append(line.split('#')[0].rstrip() + '  # [truncated]')
                break
            result_lines.append(line)
            current_size += len(line) + 1
        
        return '\n'.join(result_lines)
    
    def select_important_function_lines(self, body_lines: List[str]) -> List[str]:
        """Select the most important lines from a function body"""
        important_lines = []
        
        for line in body_lines:
            stripped = line.strip()
            
            # Skip empty lines and pure comments initially
            if not stripped or stripped.startswith('#'):
                continue
            
            # High priority: return statements, assignments, control flow
            if any(keyword in stripped for keyword in ['return ', '=', 'if ', 'for ', 'while ', 'try:', 'yield ']):
                important_lines.append(line)
            # Medium priority: function calls, variable usage
            elif '(' in stripped or any(op in stripped for op in ['+', '-', '*', '/', '.']):
                important_lines.append(line)
            # Include everything else if it's not just a comment
            else:
                important_lines.append(line)
        
        return important_lines

def create_engine():
    """Factory function to create compression engine"""
    return HydraCompressEngine()
'''
    
    # Utility manager - medium importance
    test_files['utility_manager.py'] = '''#!/usr/bin/env python3
"""
Utility manager for file operations and data processing
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional, Any

class UtilityManager:
    """
    Manages file operations and data processing utilities
    """
    
    def __init__(self, base_path: str = "."):
        self.base_path = Path(base_path)
        self.cache = {}
        self.config = self.load_configuration()
    
    def load_configuration(self) -> Dict[str, Any]:
        """
        Load configuration from file or return defaults
        """
        config_path = self.base_path / "config.json"
        
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                return config
            except Exception as e:
                print(f"Failed to load config: {e}")
        
        # Return default configuration
        return {
            "max_file_size": 1000000,
            "cache_enabled": True,
            "debug_mode": False,
            "compression_level": "medium"
        }
    
    def process_file_list(self, file_paths: List[Path]) -> Dict[str, Any]:
        """
        Process a list of files and return information about them
        """
        results = {
            "processed_files": [],
            "errors": [],
            "total_size": 0,
            "file_count": len(file_paths)
        }
        
        for file_path in file_paths:
            try:
                file_info = self.analyze_single_file(file_path)
                results["processed_files"].append(file_info)
                results["total_size"] += file_info.get("size", 0)
            except Exception as e:
                results["errors"].append({
                    "file": str(file_path),
                    "error": str(e)
                })
        
        return results
    
    def analyze_single_file(self, file_path: Path) -> Dict[str, Any]:
        """
        Analyze a single file and return detailed information
        """
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        stat_info = file_path.stat()
        
        file_info = {
            "path": str(file_path),
            "name": file_path.name,
            "size": stat_info.st_size,
            "modified": stat_info.st_mtime,
            "is_text": self.is_text_file(file_path),
            "extension": file_path.suffix
        }
        
        # Add to cache
        cache_key = str(file_path)
        self.cache[cache_key] = file_info
        
        return file_info
    
    def is_text_file(self, file_path: Path) -> bool:
        """
        Determine if a file is a text file
        """
        text_extensions = {'.py', '.txt', '.md', '.json', '.yaml', '.yml', '.js', '.html', '.css'}
        
        if file_path.suffix.lower() in text_extensions:
            return True
        
        # Check file content for text
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(1024)
                if b'\\0' in chunk:
                    return False
                
                # Try to decode as text
                chunk.decode('utf-8')
                return True
        except:
            return False
    
    def clear_cache(self) -> int:
        """
        Clear the file analysis cache
        """
        cache_size = len(self.cache)
        self.cache.clear()
        return cache_size
    
    def get_cached_result(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """
        Get cached analysis result for a file
        """
        return self.cache.get(str(file_path))

# Helper functions
def create_manager(base_path: str = ".") -> UtilityManager:
    """Create a new utility manager instance"""
    return UtilityManager(base_path)

def batch_process_files(file_paths: List[str]) -> Dict[str, Any]:
    """Batch process multiple files"""
    manager = create_manager()
    path_objects = [Path(path) for path in file_paths]
    return manager.process_file_list(path_objects)
'''
    
    # Test file - low importance, should be heavily compressed
    test_files['test_compression.py'] = '''#!/usr/bin/env python3
"""
Test cases for compression functionality
"""

import unittest
from unittest.mock import Mock, patch
import tempfile
import os

class TestCompression(unittest.TestCase):
    """
    Test cases for the compression system
    """
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.test_files = {}
        
        # Create test files
        for i in range(5):
            content = f"# Test file {i}\ndef test_function_{i}():\n    return {i} * 2"
            self.test_files[f"test_{i}.py"] = content
    
    def tearDown(self):
        """Clean up test fixtures"""
        # Remove temp files
        for file_path in os.listdir(self.temp_dir):
            full_path = os.path.join(self.temp_dir, file_path)
            if os.path.isfile(full_path):
                os.remove(full_path)
        os.rmdir(self.temp_dir)
    
    def test_compression_ratio(self):
        """Test that compression achieves expected ratio"""
        from hydracompress_engine import HydraCompressEngine
        
        engine = HydraCompressEngine(max_compression=10.0)
        result = asyncio.run(engine.compress_codebase(self.test_files, target_tokens=1000))
        
        self.assertGreater(result.compression_ratio, 1.0)
        self.assertLess(result.compressed_size, sum(len(content) for content in self.test_files.values()))
    
    def test_function_preservation(self):
        """Test that functions are preserved in compression"""
        from hydracompress_engine import HydraCompressEngine
        
        engine = HydraCompressEngine()
        result = asyncio.run(engine.compress_codebase(self.test_files))
        
        self.assertGreater(result.preserved_functions, 0)
    
    def test_class_preservation(self):
        """Test that classes are preserved in compression"""
        class_content = '''
class TestClass:
    def __init__(self):
        self.value = 42
    
    def get_value(self):
        return self.value
    
    def set_value(self, new_value):
        self.value = new_value
        '''
        
        test_data = {"class_file.py": class_content}
        
        from hydracompress_engine import HydraCompressEngine
        engine = HydraCompressEngine()
        result = asyncio.run(engine.compress_codebase(test_data))
        
        self.assertGreater(result.preserved_classes, 0)

if __name__ == '__main__':
    unittest.main()
'''
    
    # Configuration file - very low importance
    test_files['__init__.py'] = '''"""HydraCompress package initialization"""
from .hydracompress_engine import HydraCompressEngine, create_engine
from .utility_manager import UtilityManager, create_manager

__version__ = "1.0.0"
__all__ = ["HydraCompressEngine", "UtilityManager", "create_engine", "create_manager"]
'''
    
    print("🧪 TESTING IMPROVED CODE PRESERVATION")
    print("=" * 50)
    print(f"Created {len(test_files)} realistic test files")
    total_size = sum(len(content) for content in test_files.values())
    print(f"Total size: {total_size:,} characters")
    
    # Test with the improved framework
    from core.context_amplification_framework import ContextAmplificationFramework
    framework = ContextAmplificationFramework()
    
    # Simulate a realistic query that should get combinable code
    query = "implement a new compression algorithm that combines the HydraCompress engine with utility file processing"
    
    amplified = await framework.amplify_context(query, test_files)
    
    print(f"\n📊 AMPLIFICATION RESULTS:")
    print(f"Original size: {amplified.original_size:,} chars")
    print(f"Compressed size: {amplified.amplified_size:,} chars") 
    print(f"Compression factor: {amplified.amplification_factor:.1f}x")
    print(f"Estimated tokens: {amplified.amplified_size // 4:,}")
    print(f"Files included: {len(amplified.content_blocks)}")
    
    # Analyze the QUALITY of what the LLM would receive
    all_compressed_content = "\n".join(block['compressed'] for block in amplified.content_blocks)
    
    print(f"\n🔍 CODE QUALITY ANALYSIS:")
    
    # Count actual implementations vs patterns
    function_defs = len(re.findall(r'def\s+\w+\\(.*?\\):', all_compressed_content))
    class_defs = len(re.findall(r'class\s+\w+.*?:', all_compressed_content))
    import_statements = len(re.findall(r'(?:^|\n)\\s*(?:import|from)\s+', all_compressed_content))
    
    # Look for actual implementation indicators
    return_statements = len(re.findall(r'return\s+', all_compressed_content))
    assignments = len(re.findall(r'\w+\\s*=\\s*', all_compressed_content))
    control_flow = len(re.findall(r'\b(?:if|for|while|try)\s+', all_compressed_content))
    
    print(f"Functions: {function_defs}")
    print(f"Classes: {class_defs}")
    print(f"Imports: {import_statements}")
    print(f"Return statements: {return_statements}")
    print(f"Assignments: {assignments}")
    print(f"Control flow: {control_flow}")
    
    # Calculate "implementation density" - how much actual code vs structure
    total_lines = len([line for line in all_compressed_content.split('\n') if line.strip()])
    implementation_lines = return_statements + assignments + control_flow
    implementation_density = (implementation_lines / total_lines) if total_lines > 0 else 0
    
    print(f"\nImplementation density: {implementation_density:.2%} ({implementation_lines}/{total_lines} lines)")
    
    # Success criteria for LLM-combinable code
    has_functions = function_defs >= 3
    has_classes = class_defs >= 2
    has_imports = import_statements >= 3
    has_implementations = implementation_density >= 0.15  # At least 15% actual code
    within_token_limit = amplified.amplified_size // 4 <= 7500
    
    print(f"\n✅ LLM COMBINABILITY CHECK:")
    print(f"Has functions: {'✅' if has_functions else '❌'} ({function_defs})")
    print(f"Has classes: {'✅' if has_classes else '❌'} ({class_defs})")
    print(f"Has imports: {'✅' if has_imports else '❌'} ({import_statements})")
    print(f"Has implementations: {'✅' if has_implementations else '❌'} ({implementation_density:.1%})")
    print(f"Within token limit: {'✅' if within_token_limit else '❌'} ({amplified.amplified_size // 4:,}/7,500)")
    
    success = all([has_functions, has_classes, has_imports, has_implementations, within_token_limit])
    
    if success:
        print(f"\n🎉 SUCCESS! LLM will receive combinable code with real implementations!")
        print(f"✅ The pattern problem is solved - LLM gets actual code, not skeletons")
    else:
        print(f"\n💔 Still producing skeleton code - LLM will generate generic output")
        
        # Show a sample of what the LLM would actually see
        print(f"\n📄 SAMPLE OF COMPRESSED CONTENT (what LLM sees):")
        print("-" * 50)
        sample = amplified.content_blocks[0]['compressed']  # Show the most important file
        print(sample[:1000] + "..." if len(sample) > 1000 else sample)
    
    return success

def main():
    print("🔧 TESTING IMPROVED CODE PRESERVATION")
    print("=" * 60)
    
    success = asyncio.run(test_realistic_code_preservation())
    
    print(f"\n{'='*60}")
    if success:
        print("🎉 PATTERN PROBLEM SOLVED!")
        print("✅ LLM receives combinable implementations")
        print("✅ No more skeleton code with generic placeholders")  
        print("✅ HydraCompress now preserves ACTUAL CODE!")
    else:
        print("💡 STILL NEEDS IMPROVEMENT:")
        print("- Increase implementation preservation ratio")
        print("- Ensure core functions keep their logic")
        print("- Reduce pattern compression for important files")
    
    return success

if __name__ == "__main__":
    main()
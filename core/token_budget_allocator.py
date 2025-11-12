#!/usr/bin/env python3
"""
Strict token budget allocator
Ensures we NEVER exceed token limits by pre-allocating budgets
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import ast
from pathlib import Path

try:
    from .tokenizer_ollama import OllamaTokenizer
except ImportError:
    from tokenizer_ollama import OllamaTokenizer

@dataclass
class FileAllocation:
    """Token allocation for a file"""
    file_id: str
    priority: float
    allocated_tokens: int
    preservation_level: str  # 'full', 'semantic', 'signature', 'skip'
    actual_tokens: Optional[int] = None

class TokenBudgetAllocator:
    """
    Strictly allocate tokens within budget
    NO dynamic expansion, NO overflow
    """
    
    def __init__(self, total_budget: int = 31500):
        """
        Args:
            total_budget: Hard limit on tokens (31.5K for 32K context)
        """
        self.total_budget = total_budget
        self.tokenizer = OllamaTokenizer()
        
        # Reserve tokens for structure
        self.reserved = {
            'macro_dict': 500,      # Macro dictionary header
            'manifest': 300,        # File manifest
            'instructions': 200,    # System instructions
            'separators': 100,      # File separators
            'buffer': 400          # Safety buffer
        }
        
        # Available for content
        self.content_budget = total_budget - sum(self.reserved.values())
        
        # Minimum tokens per preservation level
        self.min_tokens = {
            'critical': 500,     # Full semantic preservation
            'supporting': 200,   # Key signatures + logic
            'reference': 50      # Just signatures
        }
    
    def calculate_priority(self, file_path: str, content: str) -> float:
        """
        Calculate file priority for token allocation
        Higher priority = more tokens
        """
        score = 0.0
        
        # File type priorities
        if 'test' in file_path.lower():
            score += 3.0  # Tests are critical
        if 'main' in file_path.lower() or 'app' in file_path.lower():
            score += 5.0  # Entry points critical
        if 'api' in file_path.lower() or 'handler' in file_path.lower():
            score += 4.0  # APIs important
        if 'util' in file_path.lower() or 'helper' in file_path.lower():
            score += 1.0  # Utilities less important
        
        # Content analysis
        try:
            tree = ast.parse(content)
            
            # Count important elements
            classes = sum(1 for n in ast.walk(tree) if isinstance(n, ast.ClassDef))
            functions = sum(1 for n in ast.walk(tree) if isinstance(n, ast.FunctionDef))
            
            score += classes * 2.0   # Classes are important
            score += functions * 0.5  # Functions matter
            
            # Check for entry points
            if '__main__' in content:
                score += 5.0
            if 'if __name__' in content:
                score += 3.0
                
        except:
            pass  # Not Python or parse error
        
        # Size penalty (prefer concise files)
        lines = content.count('\n')
        if lines > 500:
            score *= 0.8  # Penalize huge files
        elif lines > 1000:
            score *= 0.5  # Heavy penalty for massive files
        
        return score
    
    def allocate_tokens(self, files: Dict[str, str]) -> List[FileAllocation]:
        """
        Allocate tokens to files using strict budget
        Greedy knapsack algorithm with priorities
        """
        allocations = []
        
        # Calculate priorities
        file_priorities = []
        for file_id, content in files.items():
            priority = self.calculate_priority(file_id, content)
            file_priorities.append((file_id, content, priority))
        
        # Sort by priority (highest first)
        file_priorities.sort(key=lambda x: x[2], reverse=True)
        
        # Allocate tokens greedily
        remaining_budget = self.content_budget
        
        for file_id, content, priority in file_priorities:
            if remaining_budget <= 0:
                # No budget left, skip file
                allocations.append(FileAllocation(
                    file_id=file_id,
                    priority=priority,
                    allocated_tokens=0,
                    preservation_level='skip'
                ))
                continue
            
            # Determine preservation level based on priority and budget
            if priority >= 5.0 and remaining_budget >= self.min_tokens['critical']:
                # Critical file - preserve semantics
                allocated = min(self.min_tokens['critical'], remaining_budget)
                level = 'semantic'
            elif priority >= 2.0 and remaining_budget >= self.min_tokens['supporting']:
                # Supporting file - preserve signatures
                allocated = min(self.min_tokens['supporting'], remaining_budget)
                level = 'signature'
            elif remaining_budget >= self.min_tokens['reference']:
                # Reference file - minimal preservation
                allocated = min(self.min_tokens['reference'], remaining_budget)
                level = 'manifest'
            else:
                # Skip this file
                allocated = 0
                level = 'skip'
            
            if allocated > 0:
                remaining_budget -= allocated
                
            allocations.append(FileAllocation(
                file_id=file_id,
                priority=priority,
                allocated_tokens=allocated,
                preservation_level=level
            ))
        
        return allocations
    
    def extract_semantic_core(self, content: str, token_limit: int) -> str:
        """
        Extract semantic core within token limit
        Preserves: signatures, docstrings, key logic
        """
        preserved = []
        
        try:
            tree = ast.parse(content)
            
            # Extract imports (critical)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import) or isinstance(node, ast.ImportFrom):
                    line = ast.get_source_segment(content, node)
                    if line:
                        preserved.append(line)
            
            # Extract class/function signatures
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    # Class signature
                    preserved.append(f"class {node.name}:")
                    
                    # Class docstring
                    docstring = ast.get_docstring(node)
                    if docstring:
                        preserved.append(f'    """{docstring[:100]}..."""')
                    
                    # Method signatures
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef):
                            args = ', '.join(a.arg for a in item.args.args)
                            preserved.append(f"    def {item.name}({args}): ...")
                
                elif isinstance(node, ast.FunctionDef):
                    # Standalone function
                    args = ', '.join(a.arg for a in node.args.args)
                    preserved.append(f"def {node.name}({args}): ...")
            
        except:
            # Fallback for non-Python
            lines = content.split('\n')
            for line in lines:
                if any(kw in line for kw in ['def ', 'class ', 'import ', 'from ']):
                    preserved.append(line)
        
        # Join and truncate to token limit
        result = '\n'.join(preserved)
        tokens = self.tokenizer.count_tokens(result)
        
        if tokens > token_limit:
            # Truncate to fit
            chars_per_token = len(result) / tokens
            max_chars = int(token_limit * chars_per_token * 0.9)  # 90% to be safe
            result = result[:max_chars]
        
        return result
    
    def build_manifest(self, allocations: List[FileAllocation]) -> str:
        """
        Build file manifest for reference
        """
        manifest = ["# File Manifest", "# Priority | Tokens | Level | File"]
        
        for alloc in allocations:
            manifest.append(
                f"# {alloc.priority:5.1f} | {alloc.allocated_tokens:6} | "
                f"{alloc.preservation_level:8} | {alloc.file_id}"
            )
        
        # Summary
        total_allocated = sum(a.allocated_tokens for a in allocations)
        included = sum(1 for a in allocations if a.preservation_level != 'skip')
        
        manifest.append("")
        manifest.append(f"# Total: {included}/{len(allocations)} files, "
                       f"{total_allocated}/{self.content_budget} tokens")
        
        return '\n'.join(manifest)


def test_budget_allocator():
    """Test strict token budget allocation"""
    
    print("💰 TOKEN BUDGET ALLOCATOR TEST")
    print("=" * 60)
    
    # Create test files with different priorities
    test_files = {
        'main.py': "if __name__ == '__main__':\n    app.run()" * 10,
        'test_api.py': "def test_endpoint():\n    assert True" * 20,
        'utils.py': "def helper():\n    return 42" * 5,
        'huge_file.py': "x = 1\n" * 1000,  # Huge file should be penalized
        'api_handler.py': "class APIHandler:\n    def handle(self): pass" * 10,
        'config.py': "DEBUG = True\n" * 5
    }
    
    allocator = TokenBudgetAllocator(total_budget=5000)  # Small budget for test
    
    # Calculate priorities
    print("\n📊 File Priorities:")
    for file_id, content in test_files.items():
        priority = allocator.calculate_priority(file_id, content)
        print(f"  {file_id:20} Priority: {priority:.2f}")
    
    # Allocate tokens
    allocations = allocator.allocate_tokens(test_files)
    
    print("\n💰 Token Allocations:")
    for alloc in allocations:
        print(f"  {alloc.file_id:20} {alloc.allocated_tokens:6} tokens "
              f"({alloc.preservation_level})")
    
    # Build manifest
    manifest = allocator.build_manifest(allocations)
    print("\n📋 Manifest:")
    print(manifest)
    
    # Verify budget
    total_allocated = sum(a.allocated_tokens for a in allocations)
    print(f"\n✅ Budget Check:")
    print(f"  Allocated: {total_allocated}")
    print(f"  Budget: {allocator.content_budget}")
    print(f"  Within budget: {total_allocated <= allocator.content_budget}")
    
    return total_allocated <= allocator.content_budget


if __name__ == "__main__":
    import sys
    success = test_budget_allocator()
    sys.exit(0 if success else 1)